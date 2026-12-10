# GroundSurf Seismic — Phase 2.9.7.2

10 December 2026 · standalone cloud research preview: migration velocity analysis (MVA). Previous 2.9.7.1 application, scientific kernels, data and tests preserved byte-for-byte (`PHASE2971.sha256`). No workstation or repository changes.

## Start here

Open `examples/mva/Offline-example.html` in a browser to explore the precomputed comparison without Python. Alternatively, open `mva/index.html` and select either `examples/mva/*-viewer-data.json`. Historical viewer files are display-only; verify the archive's SHA256SUMS before use. The viewer validates array shapes and finiteness, not cryptographic authenticity.

For new calculations, use Python 3.13 (verified), with the pinned dependencies from `requirements.txt`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python mva/app.py --open
```

Open the calculation panel, load the synthetic request, review the prestack geometry, time-zero tie, velocity model, surface full-offset edges and depth windows. Confirm and calculate. Alternative velocity models are explicitly entered as scale factors (0.5–1.5, within velocity limits) or constant physical velocities (500–12000 m/s). No automatic model selection or editing of the original request. The local service uses loopback, session token, Origin check and 16 MiB request cap; it performs a new computation when exporting. Stop with Ctrl+C.

CLI (refuses to overwrite a file):

```bash
python mva/analysis.py examples/mva/heterogeneous-request.json new-analysis.zip
```

## Scientific method and contract

`groundsurf.mva.v1` wraps the validated Phase 2.9.7.1 prestack request. Full surface offset = absolute source–receiver distance along the reviewed line. 2–8 groups, left-closed/right-open except final right edge inclusive, all acquisition traces assigned once; empty bins rejected. 1–32 unique image x-grid indices with explicit depth windows. 1–5 trial models; all retain the same acquisition, input masks, datum, aperture, filter and imaging parameters. Base velocity scaling preserves spatial contrast but is not tomography. Total cap 60M pair/grid imaging work and 12M station/grid table elements across trial models, in addition to earlier engine limits.

For each candidate, the preserved first-arrival solver and all-offset migration calculate the travel-time tables. Independently partition the contributions using the same two-leg aperture taper, contiguous-run low-pass filtering, linear time interpolation and conservative input validity gate. Normalize each offset bin by its own aperture weight sum. Per-bin pair/source/receiver counts and minimum coverage gates are separate from all-offset image gates. Check partition closure: recombined *ungated* weighted contributions match the baseline full image on supported columns within 1e-6 relative/2e-7 absolute tolerance, and summed counts exactly match. Gathers are selected image columns, not a full offset image cube; surface full-offset gathers, NOT subsurface angle gathers.

For each trial at the same fixed image location and interpreter-selected window, pick the strongest positive (or negative) interior strict local maximum on the intersection of valid depth/offset cells across all trials. Reject edges, zero peaks and missing neighbors. Only bins with picks in every trial enter descriptive depth range, population SD and linear slope against squared nominal acquisition RMS offset (m/km²). At least three common picks required; otherwise statistics are null. Nominal RMS offset is computed from all acquired pairs in a bin, not its depth-dependent contributing subset. Common support means common eligible cells, not identical contributing ray pairs. No statistical confidence, automatic correlation/tracking or probability assignment. Peaks may belong to different events; inspect them manually. No automatic update, inversion, tomography or correction to a geological model. Flatness is not sufficient to establish correct absolute depth. Limited aperture, sampling, first-order point-source error, first arrivals and geometry can affect residual moveout. No anisotropy, multipathing or true-amplitude correction.

## Qualification

1. Existing independent Fermat planar-interface fixture, 50 pairs, three full-offset groups [100,175), [175,250), [250,300] m, 5 m grid, target x750/z450. At x750 the correct heterogeneous model has depth peaks [445,445,445] m, constant 2000 [340,335,325] m, scaled reference 0.9 [395,395,390] m. Range 0/15/5 m. The −10% model is relatively flat but too shallow. Separate all-offset image remains the Phase 2.9.7.1 engine output.
2. Independent homogeneous analytic point at x600/z450, 24 finite-offset pairs, full offsets 100–700 m. True 2000 m/s peaks [450,445,440] m; slow 1800 [400,390,375]; fast 2200 [495,495,505]. First assertion demanded <=5 m residual range even for the correct model; actual first-order solver retains 10 m (two grid cells). Revised benchmark acknowledges that numerical error, does not alter solver or data. Slow/fast signed slopes have opposite signs. This is a useful limitation, not universal velocity resolution.
3. Source/receiver reciprocity exact; distinct role counts swap. Muted middle offset group gives zero common support and no false score. Edge peaks rejected; seven invalid requests rejected before computation. Byte-identical archive reruns, checksum and diagnostic XYZ elevations verified. Full previous manifest preserved; full historical regression suite not rerun.
4. Local HTTP test passed: authenticated exact calculation and byte-identical download, invalid and foreign-origin requests rejected. Offline Chromium DOM test executed the distributed HTML with actual file input, trial switching, count view, common support, theme and canvas render; screenshot inspected. Live Chromium URL navigation blocked by administrator before UI interaction; end-to-end live computation remains unqualified. Firefox and Ubuntu integration not tested.

## Output

Each deterministic ZIP contains the canonical input, manifest, complete velocity grids and depth images, per-trial gather amplitudes and count/support arrays, common support, viewer-data.json, and a diagnostic-picks.csv with reviewed XY and positive-up elevation (datum minus depth). Raw grids are little-endian x-major/depth-fastest; CIG arrays location-major then offset-bin then depth-fastest. Counts int32, other exported arrays float32. Viewer JSON represents counts as float32 for rendering (exact for the bounded counts). CSV is a QC diagnostic only, NOT an approved geological horizon. Travel-time table hashes are retained in each trial's migration manifest; actual travel-time tables are recomputed by the preserved engine from canonical input, not copied into the MVA ZIP. Individual complete prestack imaging archives can still be produced with the prior CLI. Actual Studio import, field qualification and real acquisition adapter remain pending. Original time data not replaced. No publication.

## Reproduce

```bash
sha256sum -c PHASE2971.sha256
sha256sum -c SHA256SUMS
python tests/mva/test_analysis.py
python tests/mva/test_service.py
# optional Playwright and /usr/bin/chromium:
python tests/mva/test_browser.py
python tests/mva/test_live_browser.py  # pending in restricted cloud
```

Next: actual Ubuntu integration of phases 2.9.6.1–2.9.7.2, verified SU/SEG-Y and Studio physical velocity-grid exchange, field tests with real geometry and well constraints. Subsequent refinement: spatially localized physically constrained velocity trials and coherent event tracking; inversion and wave-equation migration only after appropriate independent qualification.
