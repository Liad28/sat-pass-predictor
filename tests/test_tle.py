import urllib.error
import urllib.request
import warnings
from pathlib import Path

import pytest
from skyfield.api import load

from satpass.tle import (StaleTLEWarning, archive_tle, check_tle_age, fetch_tle_text,
                         parse_tle_text, tle_age_days)

DATA = Path(__file__).parent / "data" / "iss_2014-01-20.txt"
ts = load.timescale()


@pytest.fixture
def iss():
    return parse_tle_text(DATA.read_text(), ts)[0]


def test_parse_name_and_id(iss):
    assert iss.name == "ISS (ZARYA)"
    assert iss.model.satnum == 25544


def test_epoch_parsing(iss):
    # epoch field 14020.93268519 -> 2014, day-of-year 20.93268519 -> 2014-01-20 22:23:04 UTC
    y, mo, d, h, mi, s = iss.epoch.utc
    assert (y, mo, d, h, mi) == (2014, 1, 20, 22, 23)
    assert s == pytest.approx(4.0, abs=0.5)


def test_age_sign(iss):
    assert tle_age_days(iss, iss.epoch + 2.0) == pytest.approx(2.0)
    assert tle_age_days(iss, iss.epoch - 1.0) == pytest.approx(-1.0)


def test_fresh_tle_no_warning(iss):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        check_tle_age(iss, iss.epoch + 1.0, max_age_days=3.0)


def test_stale_tle_warns(iss):
    with pytest.warns(StaleTLEWarning):
        check_tle_age(iss, iss.epoch + 10.0, max_age_days=3.0)


def test_archive_filename(tmp_path):
    import datetime as dt
    p = archive_tle(DATA.read_text(), 25544, tmp_path, date=dt.date(2026, 11, 6))
    assert p.name == "25544_2026-11-06.txt"
    assert p.read_text().startswith("ISS (ZARYA)")


# --- fetch_tle_text retry (no network, no real sleeping) ---

class _FakeResponse:
    def __init__(self, body: bytes):
        self._body = body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        return self._body


def _http_error(code):
    return urllib.error.HTTPError("https://example.invalid", code, "err", None, None)


@pytest.fixture
def fake_net(monkeypatch):
    """Patch urllib.request.urlopen with a scripted sequence of outcomes.

    Each outcome is an exception (raised) or the string "ok" (returns the ISS TLE).
    Returns (set_outcomes, calls, delays, sleep).
    """
    outcomes, calls, delays = [], [], []
    body = DATA.read_text().encode("ascii")

    def fake_urlopen(req, timeout=None):
        calls.append(req)
        outcome = outcomes.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        return _FakeResponse(body)

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    return outcomes.extend, calls, delays, delays.append


def test_fetch_retries_500_then_succeeds(fake_net):
    script, calls, delays, sleep = fake_net
    script([_http_error(500), "ok"])
    text = fetch_tle_text(25544, sleep=sleep)
    assert text == DATA.read_text().strip()
    assert len(calls) == 2
    assert delays == [1.0]


def test_fetch_500_three_times_raises(fake_net):
    script, calls, delays, sleep = fake_net
    script([_http_error(500)] * 3)
    with pytest.raises(urllib.error.HTTPError) as info:
        fetch_tle_text(25544, sleep=sleep)
    assert info.value.code == 500
    assert len(calls) == 3
    assert delays == [1.0, 2.0]


def test_fetch_404_raises_without_retry(fake_net):
    script, calls, delays, sleep = fake_net
    script([_http_error(404)])
    with pytest.raises(urllib.error.HTTPError) as info:
        fetch_tle_text(25544, sleep=sleep)
    assert info.value.code == 404
    assert len(calls) == 1
    assert delays == []


def test_fetch_retries_urlerror_then_succeeds(fake_net):
    script, calls, delays, sleep = fake_net
    script([urllib.error.URLError("connection refused"), "ok"])
    assert fetch_tle_text(25544, sleep=sleep) == DATA.read_text().strip()
    assert len(calls) == 2
    assert delays == [1.0]


def test_fetch_retries_timeout_then_succeeds(fake_net):
    script, calls, delays, sleep = fake_net
    script([TimeoutError("read timed out"), "ok"])
    assert fetch_tle_text(25544, sleep=sleep) == DATA.read_text().strip()
    assert len(calls) == 2
    assert delays == [1.0]
