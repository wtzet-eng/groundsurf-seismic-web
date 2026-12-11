# GroundSurf Seismic 2.10.0 RC2 — release qualification
11 December 2026. Portable Ubuntu x86-64 research candidate.

All numerical engines byte-identical to RC1; interface changed only
to RC2 release labels. Original four-stage workflow retained. RC1 and
2.9.9 immutable files verified. DEVELOPMENT.md deliberately extended;
archived 2.9.9 log verified against its prior checksum and current prefix.

Installer fixes: five exact locked CPython 3.12 x86-64 wheels including
pip; fixed HTTPS host, TLS validation, no redirects, bounded download
length, SHA256 for every wheel, offline wheelhouse support. pip operates
with no index, no dependencies, no inherited user configuration, hashes
required. Online clean-home install, separate offline clean-home install
with spaces in path, dependency consistency and actual Numba JIT passed.
Same-size corrupt wheel rejected before creating target; existing
environment rejected without overwriting. Bandit 26 low, zero medium or
high, no scan errors. Not a complete independent security audit.

Actual extracted ZIP tested on the same Ubuntu machine using clean HOME,
explicit environment, no inherited application paths, path with spaces.
Chromium and Firefox full native tutorial and live prestack, MVA and
regional refinement specialist tests passed. New machine not available;
network namespace isolation unavailable on host. No Windows/macOS
qualification. RC1 and RC2 setup tests do not prove all hardware support.

Field numerical regression: native SEG-Y import of three original
Alaska reels, 20,604,000 float32 samples exactly match independent IBM
decoder. 156 traces in 13 CMPs, 468,000 selected samples. Native NMO and
stack with raw and bandpass/AGC alternatives reproduce prior numerical
stack, fold and validity arrays exactly. Earlier historical-reference
correlations are approximately -0.0134 and -0.0277. No approved field
geometry, datum, depth calibration or interpretation; no field depth
migration claim. Field samples excluded from ZIP. Only summary included.

RC2 repeats metric profile export tests; no new actual Studio import
qualification, earlier actual roundtrips retained. Connector integration,
newly constructed Studio model sampling and calibration/uncertainty UI
remain outstanding.

Installer and scientific checks suitable for a labelled research preview,
not production certification. Explicit GroundSurf licence decision still
required. Independent user-machine installation and field interpretation
qualification remain open. No publication or DNS changes. Existing
public releases preserved. Advanced tutorial storyboard and actual RC2
screenshots saved; video not rendered.
