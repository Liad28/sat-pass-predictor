# Validation: ISS passes over Tel Aviv vs Heavens-Above

## Setup
- Station: lat 32.0853°, lon 34.7818°, height 20 m (same values entered on Heavens-Above).
- Code: `examples/passes_7d_tlv.py`, min elevation 10°, no atmospheric refraction.
- TLE: CelesTrak, epoch 2026-12-03 21:48 UTC (`data/tle_archive/25544_2026-12-04.txt`).
- Run: 2026-12-04 08:32 UTC. Heavens-Above queried 2026-12-04 ~08:50 UTC ("all passes"),
  local times converted to UTC (UTC+2).

## Results
Times UTC. Δ = Heavens-Above − code [s]. Heavens-Above gives max elevation in whole degrees.

| # | Date | AOS (code / HA) | TCA (code / HA) | LOS (code / HA) | Max el [deg] (code / HA) | ΔAOS | ΔTCA | ΔLOS | TLE age at TCA [d] |
|---|------|-----------------|-----------------|-----------------|--------------------------|------|------|------|--------------------|
| 1 | 2026-12-04 | 13:47:42 / 13:47:41 | 13:50:36 / 13:50:36 | 13:53:30 / 13:53:30 | 27.1 / 27 | −1 | 0 | 0 | 0.67 |
| 2 | 2026-12-05 | 06:26:41 / 06:26:40 | 06:29:58 / 06:29:58 | 06:33:16 / 06:33:16 | 61.1 / 61 | −1 | 0 | 0 | 1.36 |
| 3 | 2026-12-06 | 12:13:08 / 12:13:07 | 12:14:01 / 12:14:01 | 12:14:55 / 12:14:54 | 10.8 / 11 | −1 | 0 | −1 | 2.60 |
| 4 | 2026-12-06 | 13:47:50 / 13:47:50 | 13:51:10 / 13:51:10 | 13:54:29 / 13:54:29 | 84.4 / 84 | 0 | 0 | 0 | 2.67 |
| 5 | 2026-12-10 | 12:11:57 / 12:11:56 | 12:15:17 / 12:15:16 | 12:18:35 / 12:18:34 | 89.9 / 90 | −1 | −1 | −1 | 6.60 |

## Interpretation
- All event times agree to ≤ 1 s, which is the display resolution of both tools.
  The small, mostly one-sided offset is consistent with different rounding of fractional
  seconds, not with a physical effect.
- Heavens-Above lists passes from 10° to 10° elevation, i.e. the same threshold definition.
- No sign of atmospheric refraction in Heavens-Above: refraction (~0.09° at 10°) would make
  AOS earlier *and* LOS later by ~1–2 s; LOS here is equal or earlier.
- The agreement does not grow with TLE age (pass 5, 6.6 d). Both tools propagate the same
  (or a very similar) element set with SGP4, so they share the same along-track error
  relative to the true orbit. This comparison therefore validates the implementation
  (frames, station, event finding, threshold), not the prediction accuracy.

## Follow-up: prediction accuracy
Re-run on 2026-12-09 10:02 UTC with a fresher TLE (epoch 2026-12-08 20:58 UTC,
`data/tle_archive/25544_2026-12-09.txt`) and compared pass 5 with the prediction above.
The fresh TLE serves as a proxy for the true orbit.

| Event | Old TLE (6.60 d at TCA) | Fresh TLE (1.64 d at TCA) | Δ = fresh − old |
|-------|-------------------------|---------------------------|-----------------|
| AOS | 12:11:57 | 12:11:52 | −5 s |
| TCA | 12:15:17 | 12:15:11 | −6 s |
| LOS | 12:18:35 | 12:18:30 | −5 s |
| Max el | 89.9° | 89.6° | −0.3° |

- **Along-track:** ΔTCA ≈ −6 s → δs ≈ v·|Δt| ≈ 7.66 km/s × 6 s ≈ 46 km
  (±8 km from the 1 s display resolution), i.e. ~7 km/day averaged over 6.6 d.
- **Sign:** the fresh TLE puts the ISS *ahead* of the old prediction. The orbit decayed faster
  than the old element set's drag terms implied (smaller a → shorter period → time gained each
  orbit). A reboost between the two epochs would give the opposite sign.
- **Cross-track:** the 0.3° drop in max elevation near zenith (range ≈ 420 km) corresponds to
  ≈ 2 km, comparable to Earth's rotation during the 6 s timing shift (≈ 2.4 km at 32° N).
  Cross-track error is therefore ≲ 2 km, an order of magnitude below along-track.
- **Caveats:** single pass; the fresh TLE is itself 1.6 d old at TCA, so this measures the old
  TLE against a newer one, not against truth. A systematic error-vs-age study from the TLE
  archive is planned.