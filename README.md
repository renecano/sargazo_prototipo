# PMS · Sargassum Movement Prediction

**v0.5.2 · server: <http://74.208.218.146:3000> · demo on Vercel, still on v0.5.1: <https://pms-sargazo.vercel.app> · validation: <https://pms-sargazo.vercel.app/validacion>**

PMS (*Predicción de Movimiento del Sargazo*) estimates where a cluster of sargassum off the
Yucatán Peninsula could drift over the next 5 days (120 h) and **which stretches of coast it
would reach first**. It does so with a **Brownian particle model** that moves each particle with
the **Stokes drift of the wind waves** from SEMAR (the Mexican Navy) plus a random motion. The
result is a **probability**, not a certainty: the wave file is a sample and the model does not
include wind or currents. **Validation against the sargassum seen by satellite shows that it does
not yet predict the movement better than assuming the sargassum stays still** (see below). The
interface is in Spanish.

**v0.5.0 addresses SEMAR's seven observations** about v0.4.0: the false contact with land, the
interpolation, the moving waves, the non-uniform movement, the scales, the geographic
information and the cleanup of the interface ([table](#what-changed-in-v050)).

![PMS: arrivals table and map after tapping a stretch of coast](docs/captura_arribos.png)

*"Nautical chart" interface at 1366×768. On the left, step 3 with the arrivals table by stretch
of coast; tapping a row takes the map to that stretch and that hour. On the map, our own chart
with the model's coast, the sargassum in purple (particles with a trail and hatched density),
the red rings of the beached particles on the coastline, and the waves. Bottom right, the scales
(km, nautical miles, 1 m wave and density); at the bottom, the timeline with dates in UTC and in
Quintana Roo time.*

---

## Contents

1. [What changed in v0.5.2](#what-changed-in-v052)
   · [v0.5.1](#what-changed-in-v051) · [v0.5.0](#what-changed-in-v050)
2. [Does the model move like real sargassum?](#does-the-model-move-like-real-sargassum)
3. [The only input file](#the-only-input-file)
4. [The Brownian model](#the-brownian-model)
5. [The model's coast](#the-models-coast)
6. [Interpolation](#interpolation)
7. [The interface and the guided tour](#the-interface-and-the-guided-tour)
8. [Example: 120 h off Cancún](#example-120-h-off-cancún)
9. [How to run it locally (Windows / PowerShell)](#how-to-run-it-locally-windows--powershell)
10. [Deployment](#deployment)
11. [API](#api)
12. [Repository map](#repository-map)
13. [Tests and performance](#tests-and-performance)
14. [Honest limits](#honest-limits)
15. [Next steps](#next-steps)
16. [Questions for the professor and SEMAR](#questions-for-the-professor-and-semar)
17. [Team](#team)
18. [Credits and attributions](#credits-and-attributions)

---

## What changed in v0.5.2

**"Equipo" (team) section.** An **Equipo** button in the header (between «Acerca del modelo»,
about the model, and «Recorrido guiado», guided tour) opens a panel with the team, the
institution and the six members. It closes with the × or with Esc, and focus returns to the
button. The **guided tour** has a final step (the 15th) that points to that button. The names
live only in [`src/view/datos/equipo.json`](src/view/datos/equipo.json): the interface reads them
from there and the README repeats the list (a test checks that they match, in order and with the
same spelling). Neither the model nor the results change.

- **Phones.** The header took up a single row, and on a 390 px screen the buttons on the right
  (including «Equipo») ended up off screen. Up to 700 px wide the header becomes three rows
  (brand and status, scrollable buttons, steps), the panels take the full width, and the timeline
  hides the ±N h jumps, the dates, the cluster's speed and the jump and speed selectors so that
  the play button, the hour and the slider fit. The interface is still designed for desktop: **no
  full phone review was done** beyond these points.
- **Vercel no longer deploys on its own.** `vercel.json` had `git.deploymentEnabled.main: true`,
  so merging to `main` created a production deployment. Since the account reached the plan's
  limit, it was set to `false`. The Vercel demo stays on v0.5.1 until it is set back to `true`
  (and space is freed, see [Storage on Vercel](#storage-on-vercel)).
- Tests: `tests/test_equipo.py` (data, spelling, README, version) and four new e2e tests (panel
  with mouse and with keyboard, the six names, phone view and the final step of the tour).

## What changed in v0.5.1

**Texts for the operator.** The interface showed development information that is of no use to
whoever operates PMS at SEMAR. Now it only says what is needed to use it; the technical side is
still available in **technical mode**, which appears when the app is opened with `?tecnico=1`
(<https://pms-sargazo.vercel.app/?tecnico=1>). The warnings also remain in the API
(`/api/validacion`), in the server log (`pms.datos`) and in this documentation. Neither the model
nor the results change.

| Text removed from the screen | Where it ended up |
|---|---|
| Header «Listo · dirmarea.txt validado (2 avisos)» (ready, file validated, 2 warnings) and the «detalle» link | Header: «Listo · datos del 1 oct 2026» (ready, data from Oct 1, 2026). The warning count and the «detalle», in technical mode |
| File warnings panel: variation over time and the request to SEMAR for the real forecast, sea mask of the data vs. the model's coast (64 nodes), "6 checks without observations · 0.37 s" | Technical mode (click on the status), `/api/validacion` and the server log |
| «Validando · …» with the internal validation messages | «Cargando datos…» (loading data); the internal progress, in technical mode |
| Legend: constant waves, the file's 41 blocks are identical | Technical mode (or the forecast block +N h if the file changes) |
| Legend: sample probabilistic forecast, waves only, no wind or currents | A neutral line at the foot of the exported summary; the full limits, in this README and in `/validacion` |
| Legend: «Validación contra satélite →» link (validation against satellite) | Discreet, in «Acerca del modelo» (menu at the top right) |
| Legend: «Ver detalle» (see details: explained symbols and sources) | «Acerca del modelo» |
| Step 2: γ and K_h are preliminary, uncalibrated; the wave period is assumed T = 4.0·√H | Technical mode |
| Step 2: "Scales the Stokes drift…" | "How much the wave pushes the sargassum…" |
| Step 1: "Outside the dotted box of the grid (lat 16.92…23.00, lon −92.08…−84.08)" | "That point is outside the area with wave data…" |
| Result, «Ver detalle»: model version, simulation identifier, SHA-256 fingerprint and warnings | Technical mode. "P90 radius" becomes "Radius with 90 %" and "outside" becomes "outside the area" |
| Tooltip: "Land (model's coast)" and "extended to the coast" | "Land"; "extended to the coast", in technical mode |
| Errors with "Cause / File / Action" and paths such as `data/semar/` or `python main.py` | "The wave data could not be loaded. Check the dirmarea.txt file."; the technical cause, in technical mode |
| Guided tour: identical blocks, "preliminary and uncalibrated", "T = 4.0·√H", "Stokes drift", "0.16° grid", "sample forecast, waves only", "the limits notice at the foot" | Rewritten without that data; the legend step refers to «Acerca del modelo» |
| Exported image: probabilistic forecast, waves only, no wind or currents | Technical mode |
| Exported summary: "Limits of the model" (5 points), "File fingerprint", "identical blocks", model version | A neutral line at the foot with the link to `/validacion`; the rest, in the technical mode summary |
| Density legend: "% of the released sargassum per 0.04° cell (≈ 4.4 × 4.2 km)" | "Density: % of the released sargassum per ≈ 4 km cell" |

The legend keeps what is read on the map: km/NM scale, north, 1 m wave arrow, the density
classes and the symbols for floating and beached sargassum, central trajectory and probable zone.
The density classes stay because they are part of the map and were the answer to SEMAR's
observation 5 (density with units and ranges). The tests
`test_sin_tecnico_no_aparecen_textos_de_desarrollo` and `test_con_tecnico_aparecen_los_avisos`
go through the whole interface, the guided tour and the exported summary in both modes.

## What changed in v0.5.0

SEMAR saw v0.4.0 and made seven observations. What they liked is kept: the **guided tour** and
the **left-hand sheet that guides step by step**, now updated with everything new.

| SEMAR's observation | How it was resolved |
|---|---|
| 1. It marks contact with land where there is none | The model's coast was a hand-drawn polygon with 92 vertices. Now it is a **~105 m mask derived from the OpenStreetMap coastline**, the same one the chart draws. "Beached" means touching that line; no particle is drawn over land. [Details](#the-models-coast) |
| 2. Interpolation | All three (spatial, temporal and visual) audited and documented, with tests against analytical cases. Two faults were fixed: sea without waves next to the coast, and directions that cancel out. [Details](#interpolation) |
| 3. Moving waves | Strokes that flow toward where the wave travels; length and speed proportional to the height, synchronized with the hour. A switch to freeze or hide them; they turn off on their own with `prefers-reduced-motion`. The interface says whether the file's blocks are identical |
| 4. Make it visible that the movement is not uniform | A 6 h trail behind each particle, longer and more intense the faster it goes; the cluster's speed in knots and km/h, changing with the hour; when paused, hovering over a particle gives its speed and heading |
| 5. Scales | Double bar in km and nautical miles that follows the zoom; "1 m" wave arrow at a fixed scale at any zoom; density with units and ranges; timeline with dates in UTC and in Quintana Roo time, day marks, "hour N of 120", jumps of 3/6/12 h and speed; km, NM and knots in the results; coordinates also in degrees and minutes; initial radius at the map's scale |
| 6. Geographic information | Towns, islands, capes, bays and ports from OpenStreetMap, with labels that do not overlap and appear according to the zoom. Three base maps: our own chart (does not use the internet), satellite (Sentinel-2 cloudless 2016, CC BY 4.0) and streets |
| 7. Too much information | By default only the map, the current step, the timeline and one main result. The rest, under «Ver detalle» (see details). [What was removed](#what-was-removed-or-hidden) |

In addition:

- **Arrivals table by stretch of coast** as the main result: first arrival (date and time),
  percentage that arrives and distance traveled. Tapping a row takes the map to that stretch and
  that hour.
- **Export**: image of the map (PNG) and a one-page summary to print or save as PDF, with the
  date, parameters, arrivals table, scales and limits of the model.
- The model becomes **`pms-browniano-0.4.0`** because the coast and the interpolation change the
  results ([by how much](#how-much-the-results-change)).

## Does the model move like real sargassum?

The professor asked how we know that the model's behavior is real. v0.4.0 measured it and v0.5.0
**repeated it in full with its own model (`pms-browniano-0.4.0`) and coast**: it takes days from
2022–2026 with sargassum seen by satellite (USF's AFAI at NOAA AOML), seeds particles where it
was, moves them with the model using the real waves of those dates (MFWAM from Copernicus Marine,
written as `dirmarea.txt` in SEMAR's format) and compares against what the satellite saw 3, 5 and
7 days later. The minimum reference is to assume that the sargassum **does not move**
(persistence, E0).

<!-- validacion:inicio (generado por scripts/validar.py; no editar a mano) -->
**With 2022–2026 satellite data, the PMS model (waves only) cannot be distinguished from assuming that the sargassum does not move; not even adding currents (E4 Total SMOC current + Brownian) beats persistence.**

FSS at 25 km (1 = perfect) in 11 evaluation cases from 2025–2026 (E3's γ and K_h calibrated with 13 earlier cases), mean and 95 % CI:

| Experiment | +3 d | +5 d | +7 d |
|---|---|---|---|
| Experimento | +3 d | +5 d | +7 d |
| E0 Persistence | 0.374 [0.291–0.451] | 0.353 [0.271–0.424] | 0.363 [0.307–0.409] |
| E1 Brownian only | 0.381 [0.296–0.458]<br>Δ vs E0 +0.007 [+0.000, +0.013] | 0.357 [0.274–0.429]<br>Δ vs E0 +0.003 [-0.006, +0.013] | 0.370 [0.312–0.418]<br>Δ vs E0 +0.007 [+0.000, +0.015] |
| E2 PMS as is | 0.377 [0.296–0.449]<br>Δ vs E0 +0.002 [-0.018, +0.023] | 0.332 [0.254–0.404]<br>Δ vs E0 -0.021 [-0.044, +0.001] | 0.344 [0.278–0.407]<br>Δ vs E0 -0.020 [-0.055, +0.017] |
| E3 PMS calibrated | 0.377 [0.293–0.453]<br>Δ vs E0 +0.003 [-0.003, +0.009] | 0.351 [0.270–0.423]<br>Δ vs E0 -0.002 [-0.009, +0.006] | 0.363 [0.308–0.409]<br>Δ vs E0 +0.000 [-0.005, +0.007] |
| E4 Total SMOC current + Brownian | 0.358 [0.271–0.435]<br>Δ vs E0 -0.016 [-0.075, +0.046] | 0.284 [0.218–0.348]<br>Δ vs E0 -0.069 [-0.132, -0.003] | 0.256 [0.191–0.318]<br>Δ vs E0 -0.107 [-0.164, -0.047] |
| E5 Current without Stokes + 1 % wind + wave | 0.340 [0.259–0.414]<br>Δ vs E0 -0.034 [-0.092, +0.024] | 0.270 [0.200–0.334]<br>Δ vs E0 -0.083 [-0.143, -0.017] | 0.225 [0.162–0.287]<br>Δ vs E0 -0.138 [-0.185, -0.085] |
| E5 Current without Stokes + 2 % wind + wave | 0.297 [0.226–0.366]<br>Δ vs E0 -0.078 [-0.125, -0.034] | 0.255 [0.187–0.317]<br>Δ vs E0 -0.099 [-0.152, -0.040] | 0.199 [0.137–0.259]<br>Δ vs E0 -0.164 [-0.208, -0.122] |
| E5 Current without Stokes + 3 % wind + wave | 0.282 [0.213–0.351]<br>Δ vs E0 -0.092 [-0.145, -0.044] | 0.227 [0.168–0.280]<br>Δ vs E0 -0.126 [-0.173, -0.076] | 0.180 [0.122–0.241]<br>Δ vs E0 -0.183 [-0.228, -0.137] |

Full report with method, cases and limitations (in Spanish): [docs/validacion.md](docs/validacion.md) · page in the app: `/validacion`.
<!-- validacion:fin -->

**What changed with respect to the v0.4.0 validation** (model 0.3.0 and manual coast), FSS at
25 km in the same 11 evaluation cases, difference against persistence (E0):

| Experiment | +3 d | +5 d | +7 d |
|---|---|---|---|
| E2 PMS as is, v0.4.0 | +0.002 [−0.017, +0.024] | −0.022 [−0.045, +0.001] | −0.019 [−0.055, +0.018] |
| E2 PMS as is, v0.5.0 | +0.002 [−0.018, +0.023] | −0.021 [−0.044, +0.001] | −0.020 [−0.055, +0.017] |
| E3 PMS calibrated, v0.4.0 | +0.003 [−0.004, +0.009] | −0.002 [−0.009, +0.006] | −0.001 [−0.006, +0.005] |
| E3 PMS calibrated, v0.5.0 | +0.003 [−0.003, +0.009] | −0.002 [−0.009, +0.006] | +0.000 [−0.005, +0.007] |

**The conclusion does not change**: neither E2 nor E3 can be distinguished from persistence at
any horizon, and the calibration again chooses the minimum movement of the grid (γ = 0,
K_h = 1 m²/s). The differences are one to two thousandths. This is to be expected: the new coast
mostly changes what happens next to the shore, and the FSS is measured over all the clear sea,
where the model barely moves the sargassum in 3 to 7 days. Two things did move:

- **13 calibration cases instead of 14.** The sea that is evaluated comes from the coast mask;
  with the new one, the clear fraction of each day changes slightly. C20220304 and C20220623 drop
  out and C20220626 comes in. The 11 evaluation cases are the same.
- **E1 (random motion only) beats persistence at +3 and +7 days** by +0.007, with the lower bound
  of the interval at +0.000; in v0.4.0 only at +7 days. It is a minimal improvement, without
  waves, and cannot be attributed to PMS.

The full run took 93 min on the 8 GB computer with 2 processes
(`python scripts/validar.py --procesos 2`); if interrupted, it continues from the cache.

### What changed in v0.4.0

- **Validation** against the sargassum observed by satellite: `validacion/` package,
  `python scripts/validar.py` (everything from scratch with one command), results in
  [`docs/validacion/`](docs/validacion/), report in [`docs/validacion.md`](docs/validacion.md)
  (generated by the script; it verifies its own counts), sources in
  [`docs/fuentes_validacion.md`](docs/fuentes_validacion.md) and a `/validacion` page linked from
  «Acerca del modelo».
- **Copernicus Marine forcings** (`copernicusmarine` toolbox, free account with
  `copernicusmarine login`; the credentials do not enter the repository): MFWAM wind waves at
  0.083° (0.2° reanalysis before Nov 2022) and SMOC current at 0.083°. The wind in E5 comes from
  ERA5 via Open-Meteo. A first run with waves and current from Open-Meteo was blocked by its daily
  quota and was redone in full with Copernicus.
- **`scripts/generar_dirmarea.py`**: writes a `dirmarea.txt` with the real wind waves of a date,
  in the same format as SEMAR's (`python main.py --datos <folder>` uses it).
- **The product did not change in that version**: it kept using only `dirmarea.txt` and the
  `pms-browniano-0.3.0` model. `simular()` delegates to `integrar()` (free initial positions and
  start time) with byte-for-byte identical results.
- **CI green** again now that the repository is public.

### What changed in v0.3.0

| | v0.2.0 | v0.3.0 |
|---|---|---|
| Input | `salidadatos.txt` (wind) + `dirmarea.txt` (waves) | **Only `dirmarea.txt`**; the wind was removed from the repository and the code |
| Model | `pms-lagrangiano-0.2.0`: wind drag α·u_w + diffusion | **`pms-browniano-0.3.0`**: Stokes drift of the wave + Brownian motion |
| Parameters | α (wind drag), K_h | **γ** (wave drift factor), **K_h** |
| Grid | The wind's; the waves were interpolated (they were offset by 0.08°) | The **native** one of `dirmarea.txt`, without interpolating grids |
| Interface | Dark panel on the left and map | **"Nautical chart"**: light theme, full-screen map, **three steps** and a **guided tour** |

## The only input file

`data/semar/dirmarea.txt`: wind waves provided by SEMAR as a sample. The repository is
**public**, so the file is too; **SEMAR's authorization** to distribute it is **yet to be
confirmed** (see [`data/semar/README.md`](data/semar/README.md)).

| Element | Format |
|---|---|
| Separator | `;` |
| Header | `LON;LAT;dirolavto;alturaolavto` |
| Blocks | 41, each starting with `01OCT2026 00 h` (base date, base hour, forecast hour h = 0, 3, …, 120) |
| Rows per block | 4,794: 94 × 51 grid at 0.16°, lon −98.00 … −83.12, lat 23 … 15 (north to south, west to east) |
| `dirolavto` | Direction **from** which the wind wave comes (degrees, 0 = north) |
| `alturaolavto` | Wind wave height (m) |
| Fill | `-9.99e+08` = no data (land) → NaN |

**Model domain**: the Yucatán box aligned to that grid, lon −92.08 … −84.08 and
lat 16.92 … 23.00: 51 × 39 = 1,989 nodes, of which 1,295 have waves.

**Findings about the sample file** (verified by the validator and by
`tests/test_validador.py::test_datos_reales_de_semar`):

- The **41 blocks are identical** byte for byte: the waves do not change over time. The validator
  reports it as a warning and the model still interpolates between blocks every 3 h, so it will
  work unchanged when data that does vary arrives.
- The date (Oct 1, 2026 00 UTC) is a sample.
- In the domain, the height ranges from 0.11 to 1.82 m (mean 1.02 m). Off Cancún the wave comes
  from the ESE (~107°) with ~1.1 m.
- The file's sea mask and the model's coast differ in 64 nodes out of 1,989 (9 with waves over
  the model's "land", 55 without waves over the model's "sea"). This is to be expected: the wave
  grid is ~17 km and the coast, ~100 m.

**The validator** (`src/ingestion/validador.py`) does not stop at the first error and reports
each finding with the cause, the file and the action. It checks:

- header and columns, defective rows and a readable date (its own map of months in English);
- hours +0 to +120 every 3 h, without gaps or disorder;
- a regular 0.16° grid, rectangular, the same in all blocks, and coverage of the domain;
- fill → NaN, with direction and height missing together;
- ranges: height from 0 to 20 m and direction from 0 to 360°;
- a warning for identical blocks;
- comparison of the sea mask with the model's coast.

## The Brownian model

`pms-browniano-0.4.0`. For each particle and each step Δt = 1 h:

```
X(t+Δt) = X(t) + u_wave(X,t)·Δt + √(2·K_h·Δt)·ξ ,     ξ ~ N(0, 1) on each axis

|u_wave| = γ · 2π³·H² / (g·T³)    toward where the wave travels (dirolavto + 180°)
T = 4.0·√H                        ASSUMED period (the file has no period)
```

It is the surface **Stokes drift** of a deep-water wave. With the assumed period it simplifies to
|u_wave| ≈ γ · 0.0988·√H: with H = 1.25 m, T ≈ 4.5 s and |u_wave| ≈ **0.11 m/s** (about 9.5 km
per day).

| Parameter | What it does | Default | Range | Status |
|---|---|---|---|---|
| **γ** | Scales the Stokes drift: 0 turns it off, 1 is the base estimate, 3 triples it | 1 | 0–3 | Preliminary, uncalibrated |
| **K_h** | Intensity of the Brownian motion: how much the particles disperse at random | 10 m²/s | 0–100 | Preliminary, uncalibrated |
| Initial radius | Size of the cluster when released | 5 km | 0.5–50 | — |
| Particles | How many particles represent the cluster | 2,000 | 100–5,000 | — |
| Horizon | Simulated hours | 120 h | 24–120 | — |
| Seed | The same seed and settings give the same result | 2026 | — | — |

**The period assumption.** `dirmarea.txt` has height and direction, but no period. The Stokes
drift depends strongly on the period (∝ 1/T³). T = 4.0·√H is an approximate empirical relation
for a developing wind sea, documented in `src/config.py`, in this README and in the interface
(step 2, «Avanzado» (advanced), and the guided tour). If SEMAR provides the period, it is enough
to use it in `src/model/campos.py`.

**Implementation** (`src/model/`):

- the height and direction are interpolated in space and time as explained in
  [Interpolation](#interpolation);
- the deterministic term is integrated with the midpoint method (RK2);
- the conversion from meters to degrees corrects longitude by cos(lat);
- the segment each particle travels in a step is checked against the coast **every half cell of
  the mask (~50 m)**; if it touches it, the particle is **beached** at the last point at sea
  (bisection) and no longer moves. It is **outside the domain** if it leaves the box;
- the seed makes the runs reproducible.

**Outputs**:

- **arrivals table** by stretch of coast: time of the first arrival and of the median arrival,
  fraction of particles (High ≥ 30 %, Medium ≥ 10 %, Low ≥ 2 %, Very low), straight-line distance
  traveled (median, in km and nautical miles) and the stretch's bounding box;
- centroid of the floating particles, with its speed and heading hour by hour;
- P90 radius around it;
- JSON record with the SHA-256 fingerprint of `dirmarea.txt` and a log.

From the positions, the interface derives the **density** (percentage of the released sargassum
per 0.04° cell, ~4.4 × 4.2 km) and the **90 % zone** (the smallest set of those cells with 90 % of
the particles).

## The model's coast

**The cause of the false contact with land.** The coast in v0.4.0 was a manual simplification: 92
vertices for the peninsula, Cozumel, Isla Mujeres (4 vertices) and western Cuba. It did not come
from the grid's fill nodes, as was suspected, and the interface never drew it: the "beached" ring
appeared over the sea of the base map. Measured against the OpenStreetMap coastline, that polygon
was off by a median of 1.5 km, 8.7 km at the 90th percentile and up to 17.6 km, and it marked as
land 4,076 km² of sea in Quintana Roo (Bahía de la Ascensión, Bahía de Chetumal, Yalahau lagoon).

A case that reproduces it (the interface's default point: 21.12° N, 86.66° W, 2,000 particles,
120 h, v0.4.0): **41.5 % of the "beached" particles were more than 1 km from real land and 17.8 %
more than 3 km**. One of them "beached" at hour 36 at 21.188° N, 86.768° W, in the middle of the
Bahía de Mujeres, 3.8 km from the nearest land. Off Tulum the error was the other way around: 42 %
of the beached particles were drawn inland.

**The fix.**

- `scripts/construir_costa.py` downloads the **OpenStreetMap** coastline (`natural=coastline`
  ways, 4,009 ways and 347,412 vertices, data as of 2026-09-16), rasterizes it at **0.001°
  (~105 m)** and floods the sea from the open sea: whatever the sea does not reach is land. The
  result is `src/model/datos/costa.npz` (1 bit per cell, 86 KB). OSM was chosen because it is the
  coast seen on the map: Natural Earth 10 m is off from it by a median of 0.8 km (and marks land
  2 km from San Miguel de Cozumel), and GSHHG by a median of 0.2 km and up to 3.6 km.
- Independent check: the mask gives 188,815 km² of land in the domain; GSHHG at full resolution,
  189,183 km² (0.2 % difference).
- **The interface downloads that same mask** (`/api/costa/tierra.bin`, 63 KB with gzip) and uses
  it to paint the chart, validate the release point and animate. The tests check that the browser
  and the model give the same "land or sea" and that no particle is drawn over land, not even
  between two saved hours.
- The beaching criterion checked 4 points per step (every ~375 m with large steps) against a
  440 m mask: a particle could skip over Cancún's hotel zone or Isla Mujeres. Now it checks every
  ~50 m.
- The **stretches of coast** go from 15 to 20: Isla Mujeres, Isla Contoy, Banco Chinchorro, the
  reefs of the Campeche Bank and the Bahía de Chetumal have their own. Their limits are a PMS
  convention (fixed latitudes and longitudes, listed in `src/model/costa.py` and in the details of
  the result), not an official division.
- Positions are saved rounded to 0.0002° (~22 m). The record and the browser make sure that this
  rounding does not put on land a particle that was at sea.

### The strip north of Cancún

North of Cancún, toward Isla Contoy, the chart showed a row of "beached" rings over a line that
was barely visible. **That strip is real land**: the Isla Blanca barrier, which in the mask is 3 to
21 cells wide (about 300 m between 21.34° and 21.36° N), and Isla Contoy, about 4 cells wide. The
model beaches particles there correctly; what failed was the drawing. The chart took a single
sample of the mask per pixel and painted the edge of the land with coast ink: at zooms 9 and 10,
where a pixel covers 150 to 300 m, the barrier became an ink line 1 or 2 pixels wide or
disappeared.

Now each pixel takes up to 4 × 4 samples of the mask and is land if any of them is, and land 2
pixels wide or less is filled with the land color and has the coast ink on the outside. **The
model did not change**, only the drawing. With SEMAR's data and a release at 21.40° N, 86.65° W,
all 1,922 beached particles have land or coast drawn within 2 pixels at zooms 8.5 to 11; the test
`test_la_tierra_angosta_se_dibuja_y_lo_varado_queda_sobre_tierra_visible` checks it.

**Limits of the coast.** It does not resolve channels or inlets of less than ~200 m: lagoons that
only connect through them (Nichupté, for example) count as land. It does not distinguish beach,
mangrove, reef or pier. It depends on how the coast is traced in OpenStreetMap.

### How much the results change

Same parameters (2,000 particles, 120 h, γ = 1, K_h = 10 m²/s, seed 2026), before and after the
correction of the coast and the interpolation:

| Release point | Beached in 120 h, v0.4.0 | Beached in 120 h, v0.5.0 | Main arrival, v0.5.0 |
|---|---|---|---|
| Cancún (default point) | 100 % | 100 % | Cancún, 91.7 % |
| Off Cancún, 30 km out | 93.8 % | 77.0 % | Isla Mujeres, 33.6 % |
| Open sea (21.00° N, 86.30° W) | 18.9 % | 13.4 % | Cancún, 13.2 % |
| Cozumel Channel | 18.4 % | 99.5 % | Playa del Carmen, 54.7 % |
| Off Tulum, 20 km out | 100 % | 100 % | Tulum, 98.2 % |
| Off Sian Ka'an | 58.9 % | 99.7 % | Sian Ka'an, 99.7 % |
| Off Mahahual, 15 km out | 100 % | 100 % | Mahahual, 100 % |
| East of Cozumel | 100 % | 100 % | Cozumel, 100 % |

The two large changes (Cozumel Channel and Sian Ka'an) come from the interpolation: in v0.4.0 the
particles were left without drift in the strip of sea without waves next to the coast. Off Cancún
it drops because the coast is no longer 3 km out to sea.

## Interpolation

There are three. The rules for the first two are in `src/model/campos.py`; the interface uses the
same ones (`src/view/js/datos.js`) and a test compares both.

**a) Spatial: from the grid node to the particle's position.**

- Each value in the file is taken **at its node** (LON, LAT). The nodes fall at −92.08, −91.92…
  because SEMAR's grid starts at −98°: that 0.08° remainder is not an offset of the model.
  Compared with the real coast, the file's fill matches at 96.8 % without shifting the grid and
  between 95.8 and 97.4 % shifting it ±0.08°: there is no evidence that the values are at cell
  corners, but the difference (about 8 nodes out of 1,989) does not rule it out. It is a
  [question for SEMAR](#questions-for-the-professor-and-semar).
- Between nodes, **bilinear**: the height directly and the direction through its sine and cosine
  components (350° and 10° give 0°, not 180°). Nodes without data do not enter the average and the
  weights are renormalized. Outside the grid, the edge node is used.
- **Fixed fault 1.** The 0.16° grid left entire cells of sea without waves: 5,288 km² of the domain
  (1.4 % of the sea), including the strip off Playa del Carmen, Akumal and Sian Ka'an. A particle
  that entered there was left without drift. Now each node without data that neighbors nodes with
  data takes their average, up to 2 nodes toward the coast. 279 km² remain without waves, deep in
  the Bahía de Chetumal. The hover tells you when the wave is "extended to the coast".
- **Fixed fault 2.** If the directions being averaged cancel out (90° and 270° in equal parts), the
  result was "from the north" at full speed. Now there is no direction and the drift is zero. It
  does not happen in the sample file: the minimum resultant between neighboring nodes is 0.82.

**b) Temporal: between 3 h blocks.** Linear in height, sine and cosine. Before the first block and
after the last, the nearest one is used; the blocks can have any spacing. The integrator
(midpoint) evaluates the wave halfway through the hourly step. With the sample file the 41 blocks
are identical and it has no effect; with different blocks, the tests check that the browser and
the model give the same wave at intermediate hours.

**c) Visual: between saved hours.** The simulation saves one position per hour. The interface draws
each particle on the **straight line between the two hours around it**, so the animation is
continuous at any speed. That line is the same segment the model checked against the coast. Since
positions are saved rounded to ~22 m, a few intermediate positions graze a land cell (6 of 213,042
in the Cancún case); in that case the particle is drawn at the last point of the line that is still
at sea.

**Tests** (`tests/test_interpolacion.py`): linear field reproduced with error < 10⁻¹²; exact value
at the nodes and average at half a cell; continuity between cells; grid edge; sine and cosine;
opposite directions; nodes without data and coastal strip; exact temporal ramp, irregular blocks
and extremes; and the integrator against two exact solutions (velocity linear in time, and shear).

## The interface and the guided tour

Our own **nautical chart** design: cream paper, navy blue ink, IBM Plex Sans for text and IBM Plex
Mono for data. The map takes up the whole screen and the controls float over it.

**Visible by default**: the map, the sheet of the current step, the timeline and a minimal legend
with the scales. The **three steps**, one at a time:

1. **Release point**: click on the sea or lat/lon (also shown in degrees and minutes); the dotted
   circle is the initial radius, at the map's scale.
2. **Settings**: horizon and, folded under «Avanzado» (advanced), radius, particles, γ, K_h and
   seed.
3. **Result**: the **arrivals table** by stretch of coast (first arrival in Quintana Roo time,
   percentage that arrives and distance in km and NM). Tapping a row takes the map to that stretch
   and that hour. «Ver detalle» (see details) has the beached percentage, the radius with 90 %, the
   mean speed, the times in UTC and the parameters (in technical mode, also the model version, the
   file's fingerprint and the warnings). Two buttons export the map image and the one-page summary.

**The map.**

- **Base map** («Mapa y capas», map and layers): **our own chart**, painted with the model's coast
  mask and without internet; **satellite** (Sentinel-2 cloudless 2016 by EOX); and **streets**
  (OpenStreetMap). Over the satellite the layers switch to light strokes.
- **Towns and ports** from OpenStreetMap: they appear according to the zoom and their size, without
  overlapping. The diamond marks towns with a port or maritime terminal. Bays, channels, islands
  and reefs are in italics.
- **Waves**: strokes that flow toward where the wave travels. Their length is the height at 22 px
  per meter at any zoom, and their speed is also proportional to the height. They can be frozen
  (one arrow per node with data) or hidden.
- **Particles**: purple square with a border (light pink over the satellite) at the position
  interpolated between hours, with a 6 h trail in three tones according to speed (less than 0.2 kn,
  0.2 to 0.4 kn, more than 0.4 kn). Hollow red ring with a halo for the beached ones.
- **Density** in four classes (0.2–1, 1–5, 5–20 and ≥ 20 % of the released sargassum per 0.04°
  cell): a translucent patch with soft edges and diagonal hatching, clipped to the coast. The zone
  with 90 % is a thin line. [Colors and contrast](#sargassum-palette-and-contrast).
- **Narrow land**: barriers and islands thinner than a screen pixel (the Isla Blanca strip north of
  Cancún, Isla Contoy) are drawn as land with a minimum width, so that what is beached does not
  seem to float at sea. [Details](#the-strip-north-of-cancún).
- **Hover**: coordinates in decimals and in degrees and minutes, and the wave interpolated as in
  the model. When paused, over a particle: its speed (kn and km/h) and its heading.

**Scales and legend** (bottom right): double bar in km and nautical miles that follows the zoom,
north, 1 m wave arrow, density classes with their unit and the symbols (floating, beached, central
trajectory and probable zone). **«Acerca del modelo»** (about the model, top right) explains each
symbol, lists the sources and, discreetly, links to the validation against satellite.

**Timeline**: play or pause, "hour N of 120", a slider with one mark per day, date in UTC and in
Quintana Roo time (UTC−5), speed and heading of the cluster, jumps of 3, 6 or 12 h and speed from 3
to 24 h/s. Keys: space; ← and → one hour; with Shift, one jump.

**Status** in a single line: loading data, ready with the date of the data, calculating, or the
error in plain language. If the file is missing or invalid, an overlay says that the wave data
could not be loaded and asks to check the `dirmarea.txt` file.

**Technical mode** (`?tecnico=1`): the status carries the warning count and a «detalle» (details)
with each check of the file (cause and action); the legend, the note on the file's blocks; step 2,
the note on γ, K_h and the wave period; the result, the model version, the file's fingerprint and
the warnings; the errors, their cause, the file and the action; the exported summary, the limits
of the model and the fingerprint. **History** folded: date, main arrival and % beached; click to
reopen.

### Sargassum palette and contrast

In the first v0.5.0 the sargassum was gold, and over the chart it got mixed up with the land, which
is buff colored: the slow particle gave 1.6:1 against the land and the density patches looked like
islands. Now it is **purple** over the chart and the streets and **light pink** over the satellite,
a tone that neither the land nor the sea of any base map has, and it does not depend on tone alone:

- **floating**: filled square with a border in the color opposite to the map;
- **beached**: hollow red ring with a halo;
- **density**: a patch with soft edges and diagonal line hatching, clipped to the coast;
- **zone with 90 %**: a thin line, without straight corners.

<!-- contraste:inicio (generado por scripts/medir_contraste.py; no editar a mano) -->
WCAG contrast ratio (1 = equal, 21 = black on white) against the **median** of the land and the sea of each base map; in bold, what reaches 3:1, the WCAG minimum for graphical objects. Generated by `python scripts/medir_contraste.py`; details and light and dark extremes in [`docs/contraste.md`](docs/contraste.md).

| Element | Shape | Chart: land · sea | Satellite: land · sea | Streets: land · sea |
|---|---|---|---|---|
| Floating particle, slow | filled square with border | **3.3** · **4.3** | **5.5** · **7.2** | **3.9** · **3.5** |
| Floating particle, medium | filled square with border | **5.9** · **7.7** | **7.3** · **9.6** | **6.8** · **6.2** |
| Floating particle, fast | filled square with border | **9.9** · **12.9** | **10.1** · **13.3** | **11.5** · **10.4** |
| Density 0.2–1 % (hatching line) | diagonal hatching | 1.0 · 1.3 | 1.1 · 1.4 | 1.4 · 1.3 |
| Density 1–5 % (hatching line) | diagonal hatching | 1.3 · 1.7 | 1.5 · 1.9 | 1.9 · 1.7 |
| Density 5–20 % (hatching line) | diagonal hatching | 1.8 · 2.4 | 2.2 · 2.9 | 2.5 · 2.3 |
| Density ≥ 20 % (hatching line) | diagonal hatching | 2.6 · **3.4** | **3.1** · **4.1** | **3.4** · **3.1** |
| Zone with 90 % (line) | thin line | **6.0** · **7.8** | **6.8** · **8.9** | **7.5** · **6.7** |
| Beached | hollow ring with halo | **3.7** · **4.8** | **3.9** · **5.2** | **4.2** · **3.8** |

Measured backgrounds: own chart: land `#e3d3a8` and sea `#eef1ea`; streets: land `#e6e5c9` and sea `#cedcd6`; satellite: land `#223a35` and sea `#10223a`.

Color difference ΔE (CIE76; above ~10 it can already be told apart at a glance) between the medium floating particle and what surrounds it, with normal vision and with simulated color blindness:

| Base map | Vision | vs. land | vs. sea | vs. beached |
|---|---|---|---|---|
| Own chart | normal vision | 100 | 96 | 81 |
| Own chart | protanopia | 90 | 83 | 77 |
| Own chart | deuteranopia | 80 | 73 | 83 |
| Own chart | tritanopia | 59 | 72 | 52 |
| Streets | normal vision | 100 | 92 | 81 |
| Streets | protanopia | 87 | 76 | 77 |
| Streets | deuteranopia | 77 | 65 | 83 |
| Streets | tritanopia | 67 | 69 | 52 |
| Satellite | normal vision | 81 | 78 | 82 |
| Satellite | protanopia | 63 | 65 | 76 |
| Satellite | deuteranopia | 64 | 70 | 80 |
| Satellite | tritanopia | 72 | 80 | 61 |
<!-- contraste:fin -->

What does not reach 3:1: the low density classes, which are faint on purpose (low opacity means
little sargassum), and the particles over the lightest parts of the satellite (beaches and urban
areas), where their dark border separates them.

### What was removed or hidden

| Element in v0.4.0 | In v0.5.0 |
|---|---|
| Decorative compass rose | Removed; a north arrow remains next to the scale |
| «Mostrar oleaje» (show waves) switch in the header | Moved to the «Mapa y capas» panel, closed by default |
| Legend with 4 symbols always visible | Before simulating it only shows the scales; the symbols appear with the result |
| "% beached" and "P90 radius" as large figures in step 3 | Under «Ver detalle»; the main result is the arrivals table |
| High/Medium/Low labels in the arrivals list | Under «Ver detalle»; in the table, the percentage with a bar |
| Help text under the horizon and long guide in step 1 | One line; the explanation is in the guided tour |
| Street map (OSM roads and labels) as the background | Our own cleaner chart by default; streets and satellite, by choice |
| P90 zone in 0.16° (17 km) squares that invaded the land | 0.04° cells clipped to the coast |
| Leaflet scale control (km only) | Double km and NM bar inside the legend |

**Guided tour.** It opens on its own the first time (remembered in `localStorage`) and is always
available with the «Recorrido guiado» button. It darkens the screen, highlights the element it is
talking about and shows a card with "step k of N" and the buttons «Siguiente» (next), «Atrás»
(back) and «Saltar» (skip). Keys: Esc skips; → and Enter advance.

Its first 14 steps (v0.5.2 adds a 15th, which points to the team button):

1. welcome;
2. the data and the moving waves, with the 1 m arrow;
3. the chart: the model's coast, towns and base maps;
4. setting the point: **it waits for the user to click on the sea**;
5. the horizon;
6. γ and K_h;
7. simulating: **it waits for a real simulation off Cancún to finish**;
8. how to read the map: trails, beached particles, density and trajectory;
9. scales and legend;
10. the timeline: dates, jumps, playback speed and drift speed;
11. the arrivals table;
12. exporting the image and the summary;
13. the history;
14. closing.

It has optional voice narration (Web Speech API, es-MX), off by default, with the «Voz» (voice)
button.

| Paused, with the cursor over a particle | Satellite base map and «Mapa y capas» panel |
|---|---|
| ![Result with hover](docs/captura_resultado.png) | ![Satellite](docs/captura_satelite.png) |

| Guided tour | Invalid data (hour +57 is missing) |
|---|---|
| ![Guided tour](docs/captura_recorrido.png) | ![Data error](docs/captura_error.png) |

One-page summary, as printed: [`docs/captura_resumen.png`](docs/captura_resumen.png).
Screenshots at 1366×768 and 1920×1080 in [`docs/capturas/`](docs/capturas/).

## Example: 120 h off Cancún

Release at 21.120° N, 86.660° W (~8 km east of the hotel zone), with the default values (2,000
particles, 5 km radius, γ = 1, K_h = 10 m²/s, seed 2026):

| Stretch of coast | First arrival | Median arrival | Arrives | Travels |
|---|---|---|---|---|
| Cancún | hour 8 (Thu Oct 1, 03:00 in Quintana Roo) | hour 34 | **91.7 % · High** | 12.2 km · 6.6 NM |
| Isla Mujeres | hour 26 | hour 31 | 0.1 % · Very low | 10.2 km · 5.5 NM |
| Costa Mujeres – Isla Blanca | hour 31 | hour 47 | 8.2 % · Low | 17.2 km · 9.3 NM |

| Other results | Value |
|---|---|
| Beached at the end | **100 %**: from hour 8 to hour 70, median 35 |
| P90 radius | 5.4 km at 24 h and 3.3 km at 48 h; after that no sargassum is left afloat |
| Central trajectory | 17.1 km (9.2 NM) toward the WNW (298°) |
| Cluster speed | between 0.03 and 0.26 knots depending on the hour |

The wave comes from the ESE off Cancún, so the Stokes drift (~0.10 m/s) pushes the cluster toward
the coast. Without wind or currents (the Yucatán Current exceeds 1 m/s toward the north), this
result **is not an operational forecast**.

## How to run it locally (Windows / PowerShell)

Requirements: Python 3.12 or higher (tested with 3.14.0) and Git. Our own chart does not use the
internet; the satellite and street base maps and the fonts do.

```powershell
git clone https://github.com/renecano/sargazo_prototipo.git
cd sargazo_prototipo
python -m venv .venv
.\.venv\Scripts\Activate.ps1            # if blocked: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
python -m pip install -r requirements-dev.txt
python main.py                          # opens http://localhost:8000 (reads data\semar\dirmarea.txt)
```

Options: `--puerto 8080` (port), `--host 0.0.0.0`, `--no-navegador` (no browser),
`--datos <folder>` (data) and `--simulaciones <folder>` (simulations).

Tests and utilities:

```powershell
python -m pytest                        # quick tests, no network
python -m pytest -m e2e                 # interface tests with Playwright (uses Microsoft Edge)
python scripts/capturar_pantalla.py     # screenshots for docs/ at 1366×768 and 1920×1080
python scripts/medir_rendimiento.py     # times, memory and smoothness of the interface → docs/rendimiento.md
python scripts/construir_costa.py       # rebuilds the coast and the towns from OpenStreetMap (needs internet and scipy)
python scripts/generar_fixtures.py --destino tmp\fixture --completo   # test dirmarea.txt
```

Validation against the observed sargassum (downloads to `data/validacion/`, outside git; ~2 h the
first time, minutes afterwards with the cache):

```powershell
copernicusmarine login                  # first time only; asks for the Copernicus Marine username and password
python scripts/validar.py               # everything from scratch → docs/validacion/ and docs/validacion.md
python scripts/validar.py --solo-reporte                    # rebuilds tables and figures from the cache
python scripts/generar_dirmarea.py --fecha 2026-10-01       # dirmarea.txt with the real waves of a date
```

## Deployment

- **Vercel** (<https://pms-sargazo.vercel.app>), **v0.5.1**. Since v0.5.2 the `pms-sargazo` project
  **does not deploy on its own** (`git.deploymentEnabled.main: false`, because of the plan's
  limit); before that it deployed `main` on every push, and the other branches never created
  preview deployments. To deploy again, set `main` to `true` or use `vercel deploy --prod`. The
  function (`api/index.py`) includes `src/` (with the coast mask and the towns),
  `data/semar/dirmarea.txt` and `docs/validacion/`. On Vercel the history lives in `/tmp`
  (ephemeral) and the interface uses the synchronous endpoints. What each deployment uploads and
  how to clean up the old ones: [below](#storage-on-vercel). **The demo is public**: anyone with
  the URL can see the waves. If SEMAR does not authorize it, Deployment Protection must be turned
  on or the file removed.
- **Own servers**: the delivery one (<http://66.179.210.78:8000>), on **v0.5.1** since 2026-11-14,
  and the alternative one (<http://74.208.218.146:3000>), on **v0.5.2** since 2026-12-16 (the server
  was reinstalled on 2026-12-04; 8443 now belongs to another team and the provider filters 8010). The
  delivery one goes down when the whole server runs out of memory (809 MB without swap, shared with
  other services); the alternative one has more headroom. Measured comparison, PMS memory and the
  cause of the Nov 13 failure: [`docs/despliegue_vps.md`](docs/despliegue_vps.md), which also has the
  guide to install, update and roll back. Simulations saved with model 0.3.0 do not appear in the
  history (they use another coast); the files are not deleted.

### Storage on Vercel

The Hobby plan gives 10 GB of *Deployment Storage*. According to
[Vercel's documentation](https://vercel.com/docs/deployment-storage), it counts the build output
and the static files of **every deployment that is kept**; the function bundles are measured
separately (*Functions Storage*). A deployment stops counting when it is deleted, but the figure on
the *Usage* page is a 30-day window with the daily maximums already recorded, so it takes a while to
drop. What was done on 2026-11-11 so that PMS does not fill it:

| Per PMS deployment | Before | Now |
|---|---|---|
| Published static files | 10.46 MB in 77 files | 150 bytes in 1 file |
| `api/index` function (bundle on Vercel) | 33.29 MB | no change (see the next row) |
| Uncompressed function, built locally | 80.16 MB | 80.13 MB |
| Deployments kept | 13 (12 production and 1 preview) | 2 (current production and the previous one) |

- **Static copies.** Vercel published as static files everything it uploaded from the repository, in
  addition to bundling it in the function: `dirmarea.txt`, the code and the validation page were
  there twice, and anyone could download `/data/semar/dirmarea.txt` or `/requirements.txt`
  directly. The `public/` folder (empty on purpose) makes only that folder be published; everything
  else is served by the function, as before.
- **Allowlist.** `.vercelignore` no longer lists what is superfluous: it ignores everything and only
  lets through `api/`, `src/`, `public/`, `requirements.txt`, `.python-version`, `vercel.json`,
  `data/semar/dirmarea.txt` and `docs/validacion/`. Tests, screenshots, documentation, the
  validation's code and raw data, caches and scripts are not uploaded, and neither is anything added
  later. `tests/test_despliegue.py` checks it and fails if the project exceeds 12 MB.
- **The function could not be reduced.** Of its 80 MB uncompressed, 52 are `numpy` and 10 are the
  project's (5.1 from `dirmarea.txt` and 4.7 from the figures and tables of `/validacion`).
- **Only `main` deployed** (`git.deploymentEnabled` in `vercel.json`): a branch or a pull request
  does not create a preview deployment. The branch's tests run in CI. Since v0.5.2 `main` does not
  deploy on its own either (see above).
- **Retention.** Vercel allows setting it on all plans, but only from the dashboard:
  *Project → Settings → Build and Deployment → Deployment Retention Policy*. The project has the
  Hobby default (30 days in all states). Whatever happens, Vercel keeps the deployment with the
  production alias and the last 3 production ones.

**Measure** what a deployment uploads, without creating one:

```powershell
vercel pull --yes --environment=production
vercel build --prod --yes
python scripts/tamano_despliegue.py        # reads .vercel/output
vercel inspect https://pms-sargazo.vercel.app   # size of the function already deployed
```

`vercel build` locally does not apply `.vercelignore`; for a faithful measurement you have to build
in a copy that only has the files that are uploaded.

**Clean up** old deployments, always keeping the current production one and the previous one (so you
can roll back with `vercel rollback`):

```powershell
vercel ls pms-sargazo                 # newest to oldest
vercel alias ls                       # which deployment each domain points to
vercel rm <deployment-url-or-id> --yes   # one by one; never the first two production ones
```

A deleted deployment can be restored for a few days from *Settings → Security → Recently Deleted
Deployments*.

## API

| Method and path | Use |
|---|---|
| `GET /api/salud` | Status, versions, whether there is data and whether there are background jobs |
| `GET /api/validacion` · `POST /api/validacion` | Synchronous validation (cached) or in the background with progress |
| `GET /api/campos` | Wave direction and height per block as the model uses them (with the extended coastal strip), for the waves and the hover |
| `GET /api/ola?lon&lat&hora` | Wave and Stokes drift interpolated by the model at a point and an hour, and whether the point is land |
| `GET /api/costa` | Grid of the mask, stretches of coast with their limits and sources |
| `GET /api/costa/tierra.bin` · `/api/costa/contexto.bin` | The model's land mask (1 bit per 0.001° cell) and the context one outside the domain |
| `GET /api/localidades` | Towns, islands, capes and ports from OpenStreetMap, with their id |
| `POST /api/simulaciones` | Simulates (lat, lon, radio_km, particulas, gamma, kh_m2s, horizonte_h, semilla), saves and returns the record |
| `POST /api/trabajos/simulacion` · `GET /api/trabajos/{id}` | The same, in the background, with progress by hour |
| `GET /api/simulaciones` · `GET /api/simulaciones/{id}` | History and full record |

Errors arrive as `{"detail": {"causa", "accion", "archivo"}}` (cause, action, file):

- 409: invalid data;
- 422: parameters out of range or point on land;
- 404: nonexistent id.

Interactive documentation at `/docs`.

## Repository map

```
sargazo_prototipo/
├── main.py                       python main.py → http://localhost:8000
├── api/index.py · vercel.json    Serverless function for Vercel (`public/` and `.vercelignore`: what is uploaded)
├── data/semar/                   SEMAR's dirmarea.txt (distribution authorization to be confirmed) and its README
├── data/simulations/             Saved simulations (JSON)
├── src/
│   ├── config.py                 Domain, grid, file, γ, K_h and period assumption
│   ├── ingestion/                lector.py (SEMAR format, fill, grid) · validador.py
│   ├── model/                    campos (Stokes drift and interpolation) · simulacion · costa · metricas · conversiones
│   │   └── datos/                costa.npz (0.001° mask) · costa.json (provenance) · localidades.json
│   ├── api/                      app.py · servicios.py · almacen.py
│   └── view/                     index.html · css/carta.css · js/ (main, capas, oleaje, datos, paneles, exportar, recorrido…)
├── validacion/                   Validation against satellite: afai · inventario · casos · dirmarea · openmeteo · campos ·
│                                 experimentos · metricas · ejecutar · reporte · documento
├── data/validacion/              Cache of validation downloads (outside git and Vercel)
├── data/costa/                   Cache of construir_costa.py (outside git and Vercel)
├── scripts/                      construir_costa.py · validar.py · generar_dirmarea.py · generar_fixtures.py ·
│                                 capturar_pantalla.py · medir_rendimiento.py
├── tests/                        Quick tests + tests/fixtures (ERDDAP excerpt) + tests/e2e/ (Playwright)
├── docs/                         demo_semar.md (3-minute script) · manual_pruebas.md · validacion.md ·
│                                 validacion/ · fuentes_validacion.md · screenshots, performance and VPS guide
└── .github/workflows/ci.yml      CI: Windows and Ubuntu, Python 3.12 and 3.14, + e2e
```

## Tests and performance

**242 quick tests** (`python -m pytest`, no network) and **38 interface tests** (`python -m pytest -m e2e`),
green locally and in GitHub Actions CI (Windows and Ubuntu, Python 3.12 and 3.14, plus e2e):
[green run of PR #3](https://github.com/renecano/sargazo_prototipo/actions/runs/43125763107), with the 38 interface ones.
To review each of SEMAR's observations by hand: [`docs/manual_pruebas.md`](docs/manual_pruebas.md).

| File | What it checks |
|---|---|
| `tests/test_lector.py` | `DDMMMAAAA HH [h]` dates (including unreadable ones), 41 blocks, fill → NaN, defective rows, north-to-south grid |
| `tests/test_validador.py` | Valid fixture; identical blocks only when they are; coverage of the domain; missing file, unreadable date, absent column, missing or out-of-order hour, height and direction out of range, inconsistent fill, grid not rectangular or outside the box, mask vs. coast, other files; real file |
| `tests/test_modelo.py` | Stokes drift against the formula and against the analytical displacement with K_h = 0 (in the right direction, with cos(lat)), γ, reproducibility, dispersion √(2·K_h·t) ± 5 %, interpolation between blocks and by sine/cosine, land nodes ignored, no particle over land, leaving the domain, metrics |
| `tests/test_costa.py` | The mask matches its provenance and covers the domain; sea that the previous coast marked as land (Bahía de Mujeres, Ascensión, Chetumal, Yalahau); islands (Cozumel, Isla Mujeres, Holbox, Chinchorro, Alacranes); land area against GSHHG; island stretches without mainland coast; SEMAR's case beaches within 150 m of the coast and never over land; Isla Mujeres and Cozumel receive their own arrivals; open sea does not beach; no particle jumps a 150 m strip; the line between hours does not cross land; the 22 m rounding does not put positions on land; towns with an OSM id |
| `tests/test_interpolacion.py` | Exact bilinear in a linear field; node value without offset; continuity; edge; sine and cosine; opposite directions; nodes without data; 2-node coastal strip; temporal ramp, irregular blocks and extremes; RK2 against two exact solutions and against the integral with a real field |
| `tests/test_api.py` | 200 and saving with a fingerprint; reproducibility; jobs with progress; 409, 422 and 404; no data; the mask the interface receives is the model's; towns; `/api/ola` equal to the model; arrivals table and cluster speed; the history only lists the current model; `/validacion` page and its figures; validation warnings stay in the API and the server log |
| `tests/test_validacion.py` | ERDDAP reader with a real excerpt (`tests/fixtures`); detection (strip, clouds and their edge, adaptive threshold, regions and seam strip); `generar_dirmarea` with a format identical to SEMAR's and accepted by the validator and the model; Open-Meteo without network (units, cache, quota); chained fields and current and wind conventions; analytical FSS (1, 0, 2/3, 1 − d/n); MCC recovers synthetic displacements (also with clouds); Liu-Weisberg, bootstrap and contingency; persistence gives FSS = 1 if nothing moves; seeding; the product's integrator; reproducible case selection without overlap; verdict against E0 |
| `tests/test_paleta.py` | The sargassum palette against the measured land and sea of each base map: particles ≥ 3:1, border and halo ≥ 4.5:1, ΔE ≥ 40 with normal vision and with the three simulated color blindness types; beached distinct from floating; `docs/contraste.md` and the README block match the palette |
| `tests/test_despliegue.py` | `.vercelignore` lets everything the app uses be uploaded to Vercel (code, mask, `dirmarea.txt`, validation page with its figures and tables) and nothing from development; the project does not exceed 12 MB; only `main` deploys and no static copies are published |
| `tests/e2e/test_interfaz.py` | The chart draws the model's coast and requests no tiles; browser and model give the same land/sea; no particle over land in 480 frames; initial radius and km and NM bar to scale at three zooms; animated waves with length and speed proportional to the height, frozen, off and with reduced motion; with different blocks the browser's wave matches the model's; continuous animation and pause; trails; speed of the cluster and of a particle; timeline (dates, marks, jumps, speed); density with units and without painting land; towns without overlapping according to the zoom; base maps and attributions; arrivals table and click on a stretch; PNG image and one-page PDF summary; 14-step tour; history; errors; no data; `/validacion` from «Acerca del modelo»; without `?tecnico=1` no development text anywhere in the interface, the tour and the summary, and with `?tecnico=1` the warnings, the fingerprint and the limits |

**Local performance** (Windows 11, 8 GB of RAM; details in [`docs/rendimiento.md`](docs/rendimiento.md)):

| Operation | Time |
|---|---|
| Validating `dirmarea.txt` | 0.30 s |
| Loading the coast mask | 0.01 s (6.2 MB in memory) |
| 2,000 particles × 120 h off Cancún | 0.21 s |
| 2,000 particles × 120 h in open sea | 0.53 s |
| 5,000 particles × 120 h in open sea | 0.96 s |
| JSON record (2,000 particles) | 1.3 MB |
| Opening the page until it is ready | ~2 s, 0.25 MB transferred |

In v0.4.0 those three simulations took 0.13, 0.33 and 0.62 s; they now cost more because the coast is checked every ~50 m.

**Smoothness of the interface** (headless browser without a graphics card, 1366×768, everything on;
Chromium's CPU throttling simulates a more modest computer):

| Case | Real speed | CPU throttled 4× | Throttled 6× |
|---|---|---|---|
| 2,000 particles (default) | 31 frames/s | 23 frames/s | 15 frames/s |
| 5,000 particles (maximum) | 17 frames/s | 12 frames/s | 8 frames/s |

The trails lower their detail on their own when the computer cannot keep up, and the animated waves
are limited to 30 frames per second. These are a floor: a normal browser, with a graphics card, is
faster.

**On Vercel (v0.5.0)**, measured from Windows on 2026-11-09 (includes the network; two requests per route):

| Operation | Time |
|---|---|
| `/api/salud` | 0.28–0.36 s |
| Validation (cached) | 0.29–0.32 s |
| Wave fields | 0.33–0.42 s |
| Coast mask (72 KB compressed, byte-for-byte identical to the repository's) | 0.29–0.40 s |
| 120 h simulation off Cancún (2,000 particles, 1.3 MB record) | 1.1 s |
| The app is ready in the browser (chart, coast, towns and waves) | 2.2–3.5 s |

The interface tests also run against the deployment
(`python -m pytest -m e2e --url-base https://pms-sargazo.vercel.app`): on 2026-11-09, 32 passed and 3
were skipped, which need to start a server with their own data.

**Cold start.** A clean one could not be forced on Vercel, because the production instance was
already warm after each deployment (`/api/salud` responded in 0.36 s on the first request of
v0.5.0). With the same entry point (`api/index.py`) measured locally with v0.4.0 it cost ~1.0–1.1 s:
0.75 s to import the app and 0.30 s for the first validation; v0.5.0 adds loading the coast mask
(0.01 s). It is very far from the function's 60 s limit, so there was no need to optimize reading the
file.

## Honest limits

- **The model does not beat assuming that the sargassum does not move.** In the v0.5.0 validation
  (2025–2026 evaluation cases, FSS at 25 km) the difference against persistence is not
  distinguishable from zero at any horizon; the calibration chose the minimum movement of the grid
  (γ = 0). Today PMS provides no information about where the sargassum moves beyond where it already
  is. Table and report: [above](#does-the-model-move-like-real-sargassum) and
  [`docs/validacion.md`](docs/validacion.md).
- **Adding currents, as tested, makes it worse.** The SMOC current (with and without wind) comes close
  to the speed and direction of the displacement observed with MCC, but the FSS falls against
  persistence at +5 and +7 days and part of the particles leave the box with the Yucatán Current.
  Adding the current is not enough: we still need to understand why the predicted position drifts
  away from the observed one.
- **The satellite "truth" is noisy.** AOML's AFAI has noise on the order of the literature's
  threshold, two processing regions with a seam and many clouds: this was corrected with a threshold
  adapted to the noise, a per-region background and masks, but not even persistence reaches a
  "useful" FSS (~0.5).
- **Sample data**: the 41 blocks of SEMAR's `dirmarea.txt` are identical (the waves do not change in
  120 h). Compared with the real wind waves of that day, their height is high and the difference grows
  with the hours (see the 2026-10-01 case in the report).
- **Assumed wave period** (T = 4.0·√H): against the Copernicus wave product, the assumption was close
  to the real wind wave period, and the formula's Stokes drift close to that of the full spectrum (see
  «Período y deriva de Stokes» in the report), so it is not the main cause of the performance.
- **~100 m coast, ~17 km waves.** The coast is now the map's, but the wave still comes from a 0.16°
  grid: next to the coast, that of the nearest sea node is used (up to 2 nodes), without refraction,
  breaking or sheltering by bays. The mask does not resolve channels of less than ~200 m, and lagoons
  that only connect through them count as land.
- **The arrivals table inherits all of the above.** The "first arrival" is the first of the simulated
  particles to touch the coast: it depends on the number of particles and on the seed. The stretches
  are a PMS convention, not an official division.
- **Each particle's speed includes the random dispersion**, which with K_h = 10 m²/s is of the same
  order as the drift: it serves to show that the movement is not uniform, not as a measurement of the
  current.
- **Domain limited** to the Yucatán box and a single release at t = 0.
- **Minimal infrastructure**: JSON on disk, no users or authentication. The Vercel demo is public and
  its history is ephemeral.

## Next steps

1. **Do not use PMS to make decisions** until a version beats persistence with evaluation cases;
   present it as a *negatively* validated prototype, with its evidence.
2. **Diagnose why the current makes it worse**: compare, case by case, the MCC displacement with the
   SMOC current at the same point, review the Yucatán Current and the edge of the box (enlarge the
   domain so as not to lose particles), and try the Eulerian current alone.
3. **Improve the truth**: a second opinion with Sentinel-3 OLCI detection (Debue et al., 2026) when
   its server responds, and more cases (seasons with less cloud, criteria by area).
4. **Calibrate with more freedom** using only calibration cases: the current, wind and wave factors at
   once, and evaluate again on new cases.

## Questions for the professor and SEMAR

1. Are the 41 identical blocks of `dirmarea.txt` only a sample? When will there be a forecast that
   changes over time?
2. Does SEMAR have currents or observed drift (buoys, sargassum trajectories) to validate better than
   with the satellite?
3. Which SEMAR bulletins or detections should we compare the coastal arrivals against?
4. Is it correct to use only the wind waves, or should the swell be added?
5. Does SEMAR authorize showing the waves in a public demo such as the one on Vercel?
6. Are the LON and LAT columns of `dirmarea.txt` the position of the value (center of the node) or the
   corner of the cell? The comparison with the coast does not make it clear.
7. Do the stretches of coast in the arrivals table correspond to those SEMAR uses in its bulletins?
   Their limits are in `src/model/costa.py`.

## Team

**Equipo 2 — Predicción de Movimiento del Sargazo (PMS)**

Tecnológico de Monterrey, Campus Toluca — Ingeniería en Tecnologías Computacionales

Members:

1. Marco Aurelio Tamez Robles
2. Claudia Vanessa Hermosillo Diaz
3. René Emiliano Cano Fuentes
4. Alan Yael García Velázquez
5. José Luis Socorro Martínez
6. José Angel Vargas Carranza

The interface shows this same list behind the **Equipo** button; the source is
[`src/view/datos/equipo.json`](src/view/datos/equipo.json) and a test checks that both match.

## Credits and attributions

- Wave data: **Secretaría de Marina (SEMAR)**, sample file; distribution pending authorization.
- Validation: AFAI from the **University of South Florida** (C. Hu) via **NOAA AOML** Atlantic OceanWatch
  ERDDAP; **MFWAM** waves and **SMOC** current from **Copernicus Marine Service** (Mercator Ocean
  International): *Generated using E.U. Copernicus Marine Service Information; https://doi.org/10.48670/moi-00017, https://doi.org/10.48670/moi-00022, https://doi.org/10.48670/moi-00016*; **ERA5** wind (ECMWF / Copernicus) via [Open-Meteo](https://open-meteo.com)
  (CC BY 4.0). Details in [`docs/fuentes_validacion.md`](docs/fuentes_validacion.md).
- **Model's coast, towns and ports**: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), through the Overpass API. The derived files
  (`src/model/datos/costa.npz` and `localidades.json`) are distributed under the same license; each town
  keeps its OSM id.
- **Land outside the domain** in the chart: [Natural Earth](https://www.naturalearthdata.com) 10 m, public domain.
- **Satellite base map**: [Sentinel-2 cloudless 2016](https://cloudless.eox.at) by EOX IT Services GmbH
  (contains modified Copernicus Sentinel data, 2016), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  The 2016 layer is used because those of later years are CC BY-NC-SA.
- **Street base map** © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL).
- Coast comparison (not distributed): GSHHG 2.3.7 (NOAA and University of Hawaii, LGPL).
- [Leaflet](https://leafletjs.com) 1.9.4 (BSD-2-Clause), included in `src/view/vendor/leaflet/`.
- [IBM Plex Sans and IBM Plex Mono](https://www.ibm.com/plex/) typefaces via Google Fonts (SIL Open Font License).
- References: SEMAR IOGMC (sargassum bulletins), USF SaWS and NOAA GNOME.

Code under the [MIT](LICENSE) license. The data derived from OpenStreetMap, under ODbL.
