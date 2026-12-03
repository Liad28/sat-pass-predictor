"""Satellite pass detection: AOS / TCA / LOS events."""

from __future__ import annotations

from dataclasses import dataclass

from skyfield.timelib import Time
from skyfield.api import EarthSatellite
from satpass.geometry import look_angles, time_grid

@dataclass(frozen=True)
class Pass:
    aos: Time
    tca: Time
    los: Time
    max_el_deg: float
    aos_clipped: bool = False
    los_clipped: bool = False

def _elevation_at(sat, station, t) -> float:
    el, _, _ = look_angles(sat, station, t)
    return float(el)


def _peak_in(sat, station, a, b):
    """Highest point in [a, b], taken at an endpoint.

    Called only when find_events reported no culmination inside [a, b],
    so el(t) is monotonic there and the maximum is at a or b.
    """
    el_a = _elevation_at(sat, station, a)
    el_b = _elevation_at(sat, station, b)

    if el_a >= el_b:
        return a, el_a

    return b, el_b


def _make_pass(sat, station, aos, tca, los, aos_clipped, los_clipped):
    if tca is None:  # the peak was outside the window
        tca, max_el = _peak_in(sat, station, aos, los)
    else:
        max_el = _elevation_at(sat, station, tca)
    return Pass(aos, tca, los, max_el, aos_clipped, los_clipped)


def find_events(sat: EarthSatellite, station, t0, t1, min_el_deg=10.0) -> list[Pass]:
    times, events = sat.find_events(station, t0, t1, altitude_degrees=min_el_deg)
    passes = []
    note = None  # the "open pass": dict with aos, tca, aos_clipped
    if _elevation_at(sat, station, t0) >= min_el_deg:
        note = {"aos": t0, "tca": None, "aos_clipped": True}

    for t, ev in zip(times, events):
        if ev == 0:
            note = {"aos": t, "tca": None, "aos_clipped": False}
        elif ev == 1:
            if note is not None:
                note["tca"] = t
        elif ev == 2:
            passes.append(
                _make_pass(sat, station, note["aos"], note["tca"], t,
                           note["aos_clipped"], False)
            )
            note = None

    if note is not None:
        passes.append(
            _make_pass(sat, station, note["aos"], note["tca"], t1,
                       note["aos_clipped"], True)
        )
    return passes

def format_pass_table(passes: list[Pass]) -> str:
    """Format satellite passes as a UTC table."""
    lines = [
        f"{'Date':<10}  {'AOS':<9}  {'TCA':<8}  {'LOS':<9}  "
        f"{'Dur[min]':>8}  {'MaxEl[deg]':>10}"
    ]

    for p in passes:
        date = p.aos.utc_strftime("%Y-%m-%d")

        aos = p.aos.utc_strftime("%H:%M:%S")
        tca = p.tca.utc_strftime("%H:%M:%S")
        los = p.los.utc_strftime("%H:%M:%S")

        if p.aos_clipped:
            aos += "*"
        if p.los_clipped:
            los += "*"

        duration = (p.los.tt - p.aos.tt) * 1440

        lines.append(
            f"{date:<10}  {aos:<9}  {tca:<8}  {los:<9}  "
            f"{duration:8.1f}  {p.max_el_deg:10.1f}"
        )

    return "\n".join(lines)