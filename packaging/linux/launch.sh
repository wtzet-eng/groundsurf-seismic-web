#!/bin/sh
set -eu
app=/usr/lib/groundsurf-seismic
[ "$(id -u)" != 0 ] || { echo 'Run GroundSurf as an ordinary user.' >&2; exit 1; }
data=${XDG_DATA_HOME:-"$HOME/.local/share"}/GroundSurf/Seismic
mkdir -p "$data/runs"
export CWPROOT="$app/seismic-unix" PYTHONDONTWRITEBYTECODE=1
if [ "${1:-}" = --setup-advanced ]; then
 shift
 command -v python3.12 >/dev/null || { echo 'Advanced setup requires Python 3.12 and venv.' >&2; exit 1; }
 exec python3.12 -I "$app/workspace210rc2/setup_research.py" "$data/research-venv" "$@"
fi
export GS_ADVANCED_PYTHON=''
if [ -x "$data/research-venv/bin/python" ] && "$data/research-venv/bin/python" -I -c 'import numpy,scipy,numba; assert (numpy.__version__,scipy.__version__,numba.__version__)==("2.3.5","1.17.0","0.65.1")'; then
 GS_ADVANCED_PYTHON="$data/research-venv/bin/python"
fi
cd "$app"
case "${1:-}" in
 --no-browser) shift; [ "$#" = 0 ]; exec /usr/bin/python3 -I "$app/workspace299/serve.py" --app "$app/GroundSurf-Seismic-2.10.html" --store "$data/runs";;
 '') echo 'GroundSurf Seismic local workspace. Keep this terminal open; Ctrl+C stops the service.' >&2; exec /usr/bin/python3 -I "$app/workspace299/serve.py" --app "$app/GroundSurf-Seismic-2.10.html" --store "$data/runs" --open;;
 *) echo 'Use groundsurf-seismic [--no-browser | --setup-advanced]' >&2; exit 2;;
esac
