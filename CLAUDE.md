# CLAUDE.md

## Project
Satellite pass predictor: TLE + ground station -> passes (AOS/TCA/LOS, max elevation),
look angles, plots. Python 3.11, Skyfield (SGP4), numpy, matplotlib, pytest.
Public portfolio repo: https://github.com/Liad28/sat-pass-predictor

This is also a learning project. The owner (Liad) is learning software development:
he writes the core logic himself and gives you scoped tasks (tests, refactors, reviews, bug fixes).

## Layout
- `src/satpass/` - the package (`tle.py`, `geometry.py`, `passes.py`); src layout, editable install
- `tests/` - pytest; fixed TLE in `tests/data/`
- `examples/` - runnable scripts; network access and printing live here
- `data/tle_archive/` - every downloaded TLE, committed to git
- `docs/` - `theory.md`, figures

## Commands (Windows, PowerShell, PyCharm terminal; `.venv` is already active)
- Install: `pip install -e ".[dev]"`
- All tests: `pytest` (all must pass)
- One test: `pytest tests/test_passes.py::test_name -v`
- Example: `python examples/passes_7d_tlv.py` (downloads a TLE and writes it to `data/tle_archive/`)

## Code rules
- Computation goes in the package as pure functions; network and printing only in `examples/` or the CLI.
- Every new module or behavior change gets at least one pytest test.
- A bug fix starts with a test that fails on the bug.
- Tests never use the network; use the fixed TLE in `tests/data/`.
- Never edit or weaken an existing test just to make code pass.
- Times in UTC (Skyfield `Time`), angles in degrees, distances in km. State assumptions in docstrings.
- No new dependencies and no changes to `pyproject.toml` without asking.
- Do not modify `data/tle_archive/` or `tests/data/`.

## Physics - ask before changing
- Propagation: SGP4 via Skyfield `EarthSatellite`. Frames: Skyfield TEME -> ITRS -> topocentric.
- No atmospheric refraction.
- Pass definition: `min_el_deg` default 10 deg; clipped passes are kept and flagged
  (`aos_clipped` / `los_clipped`), not dropped.

## Git
- Liad runs every git command that changes commits or branches
  (add, commit, merge, push, branch, switch).
- You may run `git status`, `git diff`, `git log`.
- You may run `git restore <path>` only on files you changed in the current task,
  and only after naming the files and the reason: it discards uncommitted changes permanently.
- His conventions: Conventional Commits (`feat:`, `fix:`, `test:`, `docs:`, `chore:`),
  `git add` with explicit paths, one commit per logical unit.
- Do not touch `.idea/` or `.venv/`.

## Working with Liad
- Stay inside the task. Stop and ask before architecture changes, refactors beyond the task,
  or any decision where several reasonable options exist (give short pros/cons).
- Keep diffs small and focused.
- Explain each command you run and why.
- When done, report: files changed and what changed, tests run and results,
  open issues, decisions needed from him.