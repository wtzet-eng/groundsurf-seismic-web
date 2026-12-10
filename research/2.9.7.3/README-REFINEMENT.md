# GroundSurf Seismic 2.9.7.3 — Geologically constrained velocity refinement
10 December 2026 · independent cloud research preview. No workstation, repository or published application changes.

## Start here
Open `examples/refinement/Offline-example.html` in a browser. The embedded example runs without Python or internet. Select all, development or held-out sources, then compare trial velocity grids, depth images and offset gathers. The result is display-only, not an approved geological model. Alternatively open `refinement/index.html` and import `viewer-data.json` from a regional comparison archive.

To calculate new results, use Python 3.13 (verified) and pinned dependencies in requirements.txt:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python refinement/app.py --open
```

Load the example or a regional request. Review geometry, datum and interval velocity assumptions in the canonical request, edit region bounds, wells, scale trials, holdout source indices and independent depth ties. Confirm explicitly. The local service does not persist live results; export recalculates the request. Stop with Ctrl+C. CLI:

```bash
python refinement/engine.py examples/refinement/request.json new-refinement.zip
```

## Scientific contract
The input wraps the immutable 2.9.7.2 MVA request with only an unchanged Baseline trial. A physical interval velocity grid in metres, common vertical datum, projected or reviewed local metric XY and unmigrated finite-offset recording times (no NMO) are mandatory. Regional controls are disjoint axis-aligned rectangular index ranges [x start, x end, z start, z end], inclusive, on the given depth grid. Each region has a reviewed geological evidence reference and bounds in m/s. Scale factors 0.75–1.25, 2–5 distinct trials including unchanged baseline. No clipping, smoothing or lateral extrapolation. Velocity changes only in the designated editable cells, with complete well columns excluded. Protected columns preserve the pre-existing calibrated model; no new inversion of checkshot data. Baseline checkshots (depth m, TWT ms from common datum) are verified using piecewise-linear slowness integration, with exact partial-cell integral. Baseline must pass each stated tolerance before migration. Preserves protected values bit-for-bit. Bounds govern editable cells; locked cells are not adjusted to regional bounds. Rectangles can represent simple geological blocks but are not general faulted surfaces or geological unit masks. Evidence references are user assertions, not independently authenticated measurements.

Source holdout explicitly partitions source grid indices. No trace or source occurs in both subsets, but receivers and systematic errors can be shared. Full, development and holdout migrations use identical trial grids and imaging parameters. This is a fixed descriptive validation split, not independent acquisition, formal cross-validation or automatic fitting. Select the holdout before examining outcomes; repeated tuning against held-out results would compromise validation. Full and partitioned images are produced independently by the previous first-arrival prestack engine. Gather closure against the all-offset image verified per partition. Diagnostics use common eligible depth/offset cells and common signed peak bins across trials within each partition. At least three common bins for descriptive residual range, slope and independent depth tie error. Ties are optional at designated image locations, with depth and tolerance from separate stated evidence. They are compared to picked peaks, not used to calculate velocities, travel times or migration. No model is selected even if all ties pass. No automatic tomography, inversion, event correlation, uncertainty probability or true-amplitude imaging.

## Qualification
50 independently ray-modelled finite-offset traces from the previous planar interface fixture; 5 m grid, known target x750/depth450 m. Baseline left block 1600 m/s, right editable block 2200 m/s; true right velocity 2600 m/s. Two synthetic calibrated well columns, one left at x100 m and one right at x1200 m, both entire columns locked (262 grid cells). Checkshots at 450 m have TWT 562.5 ms and 346.153846 ms. Maximum numerical residual about 1e-12 ms. 15,720 cells changed in right-block trials only. 25 development and 25 held-out traces, disjoint source sets; receivers can overlap. Independent synthetic depth reference 450 m, tolerance 10 m. Held-out peaks at x750 m: baseline [375,375,375], 2600 [445,445,445], 2750 [470,475,475] m. Max absolute depth tie residual 75, 5, 25 m. Full dataset gives same peaks; development baseline [375,370,370] m and other models as held-out. Incorrect flat baseline intentionally retained. Correct model depth error one grid cell. This uses synthetic target truth, not a measured field reflector. Eight invalid configurations rejected. Protected columns, unchanged outside cells, disjoint sets, repeat identical archives, grid exports and all archive checksums independently verified. Offline Chromium actual embedded HTML rendering, partition/model switching, coverage display, theme and separate saved JSON file import passed. Initial test reused the same JavaScript page context and timed out during second import; isolated in a fresh page and passed both. Screenshot inspected. HTTP local service independently verified authentication, foreign origin rejection, duplicate/nonfinite JSON rejection and exact calculation/ZIP export. Live browser-to-service interaction not rerun in cloud (previous releases blocked by loopback policy). Firefox, Ubuntu native integration, Studio model import and field qualification remain pending. Previous 2.9.7.2 package files preserved byte-for-byte; full previous regression suite not rerun.

## Output
ZIP contains canonical request, regional report, protected mask, full regional viewer data, and each partition's velocity grids, depth images, support, CIG amplitudes/counts and diagnostic-picks.csv. Little-endian raw arrays, x-major/depth-fastest; CIG location-major/offset/depth. Each migration manifest records exact velocity and input/geometry hashes and solver provenance; travel-time tables reproducible from preserved kernels, not included. QC CSV picks are not approved geological horizons. No true Studio model exchange, no SEG-Y ingestion in this standalone phase. Archive and package SHA256SUMS provided; hashes prove internal consistency rather than authenticity.

## Reproduction
```bash
sha256sum -c PHASE2972.sha256
sha256sum -c SHA256SUMS
python tests/refinement/test_engine.py
python refinement/build.py
python tests/refinement/test_service.py
# optional Playwright and /usr/bin/chromium:
python tests/refinement/test_browser.py
```

Next: integrate the cloud phases into the verified Ubuntu workspace; accept reviewed Studio unit-based physical velocity grids and actual borehole checkshots; test real acquisition geometry/SEG-Y and depth-domain exchange, then qualify event tracking and model updates before considering inversion.
