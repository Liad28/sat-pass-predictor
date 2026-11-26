"""Satellite pass detection: AOS / TCA / LOS events."""

from __future__ import annotations

from dataclasses import dataclass

from skyfield.timelib import Time
import numpy as np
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
    """Highest point between a and b, found by sampling every 10 s."""
    hours = (b.tt - a.tt) * 24.0
    t = time_grid(a.ts, a, hours=hours, step_s=10.0)
    el, _, _ = look_angles(sat, station, t)
    i = int(np.argmax(el))
    return t[i], float(el[i])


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