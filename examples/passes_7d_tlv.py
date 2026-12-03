"""ISS passes over Tel Aviv for the next 7 days (UTC table)."""

from pathlib import Path

from skyfield.api import load

from satpass.geometry import make_station
from satpass.passes import find_events, format_pass_table
from satpass.tle import check_tle_age, get_satellite, tle_age_days

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "data" / "tle_archive"
ISS = 25544
TLV = (32.0853, 34.7818, 20.0)  # lat [deg], lon [deg], height [m]
DAYS = 7
MIN_EL = 10.0

ts = load.timescale()
sat = get_satellite(ISS, ts, ARCHIVE)
station = make_station(*TLV)

t0 = ts.now()
t1 = ts.tt_jd(t0.tt + DAYS)
check_tle_age(sat, t0)

passes = find_events(sat, station, t0, t1, min_el_deg=MIN_EL)

print(f"{sat.name} over Tel Aviv, min el {MIN_EL:.0f} deg, {DAYS} days from "
      f"{t0.utc_strftime('%Y-%m-%d %H:%M')} UTC")
print(f"TLE epoch {sat.epoch.utc_strftime('%Y-%m-%d %H:%M')} UTC, "
      f"age {tle_age_days(sat, t0):+.2f} d now, "
      f"{tle_age_days(sat, t1):+.2f} d at window end")
print(f"{len(passes)} passes (* = clipped at window edge)\n")
print(format_pass_table(passes))