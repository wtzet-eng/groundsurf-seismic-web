GroundSurf Seismic | 2.9.2 public research preview
Ubuntu 24.04 x86-64, Python 3.12 and NumPy. No registration.
Extract the archive, open a terminal in the folder, run:
  sudo apt install python3-numpy
  bash launch.sh
The application opens at a random loopback-only address. Keep the terminal
open; Ctrl+C stops it. No public backend and no survey uploads.
For archived shell replays, set CWPROOT to the absolute path of this
bundle's seismic-unix folder before running replay.sh. Original evidence
and derived files remain local. The processing store defaults to
~/Downloads/GroundSurf-Seismic-Processing; no automatic deletion or disk quota.
The HTML alone supports inspection, geometry and QC; native operations
require this local launcher. Windows/macOS native builds are not supplied.
Research preview only; not validated for production decisions. Constant
velocity post-stack migration only. Residual statics and advanced field
qualification remain experimental. No independent security audit.
Seismic Unix 44R28 by CWP, Colorado School of Mines, redistributed under
its original terms in notices/LEGAL_STATEMENT and ACKNOWLEDGEMENTS.
FFT.js by Fedor Indutny (MIT), notice included. No institutional endorsement.
GroundSurf is an independent project. The example is synthetic, not Alaska.
