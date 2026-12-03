from satpass.passes import find_events, Pass, format_pass_table
from pathlib import Path

import pytest
from skyfield.api import load

from satpass.geometry import make_station
from satpass.tle import parse_tle_text

DATA = Path(__file__).parent / "data" / "iss_2014-01-20.txt"
TLV = (32.0853, 34.7818, 20.0)  # lat [deg], lon [deg], height [m]

@pytest.fixture(scope="module")
def iss_setup():
    ts = load.timescale()
    sat = parse_tle_text(DATA.read_text(), ts)[0]
    station = make_station(*TLV)
    return ts, sat, station


@pytest.fixture(scope="module")
def iss_passes_24h(iss_setup):
    ts, sat, station = iss_setup
    t0 = sat.epoch
    t1 = ts.tt_jd(t0.tt + 1.0)
    return find_events(sat, station, t0, t1)


def test_event_order(iss_passes_24h):
    for p in iss_passes_24h:
        assert p.aos.tt < p.tca.tt < p.los.tt

def test_finds_passes(iss_passes_24h):
    assert len(iss_passes_24h) >= 1


def test_max_el_above_threshold(iss_passes_24h):
    for p in iss_passes_24h:
        assert p.max_el_deg >= 10

def test_pass_clipped_at_window_start(iss_setup, iss_passes_24h):
    ts, sat, station = iss_setup
    first = iss_passes_24h[0]
    mid = (first.aos.tt + first.tca.tt) / 2
    t0 = ts.tt_jd(mid)
    t1 = ts.tt_jd(first.los.tt + 600 / 86400)
    clipped = find_events(sat, station, t0, t1)
    assert len(clipped) == 1
    assert clipped[0].aos_clipped
    assert not clipped[0].los_clipped

def test_pass_clipped_at_window_end(iss_setup, iss_passes_24h):
    ts, sat, station = iss_setup
    first = iss_passes_24h[0]

    t0 = ts.tt_jd(first.aos.tt - 600 / 86400)
    mid = (first.aos.tt + first.tca.tt) / 2
    t1 = ts.tt_jd(mid)

    clipped = find_events(sat, station, t0, t1)

    assert len(clipped) == 1
    assert not clipped[0].aos_clipped
    assert clipped[0].los_clipped
    assert clipped[0].aos.tt <= clipped[0].tca.tt <= clipped[0].los.tt

def test_table_has_row_per_pass(iss_passes_24h):
    table = format_pass_table(iss_passes_24h)
    lines = table.splitlines()

    assert len(lines) == len(iss_passes_24h) + 1


def test_table_empty():
    table = format_pass_table([])
    lines = table.splitlines()

    assert len(lines) == 1