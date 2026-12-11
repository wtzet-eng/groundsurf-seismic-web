# GroundSurf Seismic — Advanced processing: from seismic observations to geological depth images

Production plan for a narrated tutorial, using the RC2 interface. Target
duration: approximately 12–15 minutes, adjustable to the recording pace.
Use actual application recordings at 1080p. Narration: English, Ashley
in Clipchamp. Each parameter discussed must be visible while explained.
The example is synthetic; it is not a field-data validation.

## 00:00 — The geological question (opening)
Visual: four workflow stages, then stack and depth image.
Narration: Seismic processing is not just a way to make a section look
clearer. We want to establish where reflections originate in the ground.
That means testing our assumptions about how seismic waves travel. Today
we will build a time section, compare migration methods, convert time
to depth, and use geological constraints to test a depth image.

## 00:45 — Survey and acquisition geometry
Visual: 01-import, 02-shot-gather, 03-reviewed-geometry.
Action: start local launcher; open Tutorial-survey.su; import
Tutorial-geometry.csv; review synthetic local metres, increasing X, CMP
width 40 m; approve. Show 189 traces, 750 samples at 2 ms, geometry.
Narration: Each trace records amplitude over time. Sources and receivers
are different locations. The geometry tells us where each observation
belongs. A common midpoint is halfway between source and receiver.
Reviewing geometry does not change the original seismic samples.
We use synthetic local coordinates, not a real-world CRS.

## 02:00 — Signal conditioning and quality control
Visual: 04-filter-preview; show spectrum, input operation and preview.
Action: bandpass corners 8, 14, 55, 75 Hz. Preview then reject for the
reproducible tutorial. Show that a preview is not an applied operation.
Explain four corners: transition bands 8–14 and 55–75 Hz; middle passband.
Narration: Filtering changes frequency content, not the geology.
The frequencies are illustrative, not recommendations for all surveys.
Inspect the original and the preview before deciding. Rejecting this
operation preserves the analytical test dataset used for the next steps.

## 03:00 — CMP sorting, semblance and NMO
Visual: 05-cmp through 10-native-nmo.
Action: build raw CMP product, inspect CMP 20 (nine traces). Scan CMP 10
and 30; first velocity 1500 m/s, 41 trials, time stride 1. Show actual
velocity increment in the UI. Pick 2000 m/s at 400 and 480 ms respectively.
Preview NMO, build model, apply native correction.
Narration: Longer offsets generally travel farther. Normal moveout
correction attempts to align reflections in time before stacking.
Semblance measures coherence across traces for trial velocities.
This example has a known constant physical velocity of 2000 m/s;
in real data moveout velocity must not be treated automatically as
physical interval velocity. Review stretch and statics before applying.

## 04:45 — Stacking and coverage
Visual: 11-stack, 12-live-fold, 13-validity; show 21 CMPs and min fold 3.
Narration: Stacking combines aligned amplitudes. Coherent reflections
reinforce each other; some incoherent noise averages out. Fold tells
us how many supported observations contribute, not geological certainty.
A muted or unsupported sample is not a measured zero amplitude.
The synthetic reference gives two reflectors across 21 CMPs.

## 06:00 — Time migration alternatives
Visual: 16-migration, 17-variable-migration-comparison,
18-local-migration-comparison. Keep common display scaling.
Action: show Stolt constant-velocity method; accept explicit zero-fill
assumption, explain alias warning. Show phase-shift interval control
[[0,1800],[800,2500]] (time ms, physical m/s). Show local effective
velocity controls [[10,[[0,1800],[800,2300]]],[30,[[0,2000],[800,2600]]]].
Narration: Migration attempts to reposition reflection energy.
Stolt assumes constant velocity. Phase-shift migration allows vertical
velocity variation with lateral invariance. The local-time method
uses effective velocities varying in time and along the section, but
does not model ray bending. These contrasting parameters are deliberate
sensitivity trials, not improved estimates for this homogeneous model.
Time migration still produces a time-domain section.

## 08:00 — Time-to-depth conversion is not depth migration
Visual: 19-depth-conversion, 20-depth-alternatives.
Action: source stack; explicit zero elevation and Synthetic local time
zero; constant 2000 m/s interval controls at both line ends, sample
step 2 m. Convert picks at CMP 10 (400 ms) and CMP 30 (480 ms).
Compare constant 2200 m/s. Show depths 400/480 m versus 440/528 m.
Narration: Two-way travel time includes a journey down and back.
For a constant vertical velocity, depth equals velocity times time
divided by two, using seconds. This vertical conversion does not
reposition dipping energy or correct lateral refraction. Changing a
velocity assumption changes our interpretation of reflector depth.

## 09:30 — Prestack depth imaging
Visual: 21-prestack-depth, 22-poststack-depth; show controls and coverage.
Action: current unmigrated CMP input, homogeneous physical velocity
2000 m/s, square spacing 10 m, maximum depth 800 m, datum elevation 0,
Synthetic local time zero, aperture 400 m per leg, frequency 25 Hz,
minimum traces 3, sources 2, receivers 2. Show acknowledgement of
repeated/reciprocal pairs and invalid support. 105 of 189 traces retained;
84 identities recorded. Compare poststack image.
Narration: Prestack depth migration uses source and receiver travel
times through a physical model. We sum the two paths and sample the
unmigrated observations. No NMO is applied to those traces. This
research implementation requires a straight line and a common surface
datum. The subset is a restrictive experimental choice, not a generally
recommended treatment of reciprocal observations. Poststack depth
imaging instead treats the stack as zero-offset-equivalent data.
Coverage counts are not true illumination or confidence.

## 11:15 — Migration velocity analysis and geological refinement
Visual: chromium-native-mva and chromium-live-refinement.
Action: export native prestack request; open Migration velocity
analysis; import handoff; specify offset edges [0,80,160,240,320] m,
location [56,350,550] (grid index and depth window), baseline and 0.9
velocity-scale trial. Then switch explicitly to independent synthetic
lateral-contrast benchmark in geological refinement. Show region,
well checks, 262 protected cells and held-out source results.
Narration: Common-image gathers compare reflection positioning at
different surface-offset groups. Residual moveout can reveal an
inappropriate model, but flatness alone is not proof. In a separate
synthetic model, 2200 m/s in the right block gives a flat reflector
at 375 m. The 2600 m/s alternative recovers 445 m, compared with the
known depth of 450 m. Borehole columns remain unchanged. The model
is not automatically chosen. We compare independent geological ties
and held-out observations before accepting any interpretation.

## 13:15 — Exchange with GroundSurf Studio
Visual: actual Studio profile import recording. Show exchange.json,
relative amplitude CSV, physical velocity CSV, reviewed horizontal
reference, elevation datum and endpoints. Show positive-up elevation,
unsupported cells as blank and source files retained.
Narration: Depth imaging is useful when it can be connected with
geological observations. Export numerical profiles, review the frame,
then import in Studio. The samples retain their positions and values.
The current exchange does not automatically extract a new geological
model from Studio. Interpret and compare the results, then save them.

## 14:30 — Closing
Visual: overview and links to synthetic data and release instructions.
Narration: The purpose of processing is not to make every image look
convincing. It is to make the reasoning behind an interpretation visible.
Keep the observations, assumptions and alternative results together.
GroundSurf Seismic is research software. These controlled synthetic
tests are not a substitute for independent field-data qualification.

Production notes: capture parameter panels before every calculation,
then show results and uncertainty or support. Do not narrate a button
that is not visible. Use 2.10 RC2 screen recordings; retain actual
screenshots as editing references. No completed video or narration
audio is claimed by this storyboard.
