#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
arch=$(uname -m)
test "$arch" = arm64 || test "$arch" = x86_64
python - <<'PY'
import pathlib,zipfile,hashlib,shutil,json
P=pathlib.Path
base=P('qualification/macos-app');base.mkdir()
archive=P('qualification/rc3.zip')
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='f2943f63a4bacc5680dfbd1fb9d00a144d1d51229961a54cbb6728d1e298feae'
with zipfile.ZipFile(archive) as z:
 for m in z.infolist():
  assert m.filename.startswith('GroundSurf-Seismic-2.10-RC3/')
  rel=P(m.filename.split('/',1)[1])
  assert not rel.is_absolute() and '..' not in rel.parts
  if str(rel).startswith('seismic-unix/') or rel.name in ('launch.sh','setup-advanced.sh'):continue
  p=base/rel
  if m.is_dir():p.mkdir(parents=True,exist_ok=True)
  else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(m))
binroot=base/'seismic-unix/bin';binroot.mkdir(parents=True)
for p in P('qualification/macos-native/bin').iterdir():shutil.copy2(p,binroot/p.name)
shutil.copy2('packaging/macos/source-manifest.json',base/'notices/macos-source-manifest.json')
PY
python -m PyInstaller --noconfirm --clean --onedir --name GroundSurf-Seismic --target-architecture "$arch" --paths qualification/macos-app --collect-all numpy --add-data 'qualification/macos-app/workspace21/alaska-reels.json:workspace21' --add-data 'qualification/macos-app/workspace210rc2/wheels.json:workspace210rc2' packaging/macos/launcher.py
bundle="dist/GroundSurf-Seismic"
cp -R qualification/macos-app "$bundle/app"
for f in "$bundle/app/seismic-unix/bin/"*; do
  codesign --force --sign - "$f"
  codesign --verify --strict "$f"
  lipo "$f" -verify_arch "$arch"
done
python - <<'PY'
import json,pathlib,hashlib
p=pathlib.Path('dist/GroundSurf-Seismic/app')
(p/'notices/macos-native-binaries.json').write_text(json.dumps({x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted((p/'seismic-unix/bin').iterdir())},indent=2))
PY
cat > "$bundle/Launch GroundSurf Seismic.command" <<'SH'
#!/bin/bash
set -e
cd "$(dirname "$0")"
echo 'GroundSurf Seismic — native processing, local browser workspace. Keep this terminal open; Ctrl+C stops the local service.'
exec ./GroundSurf-Seismic
SH
chmod 755 "$bundle/Launch GroundSurf Seismic.command"
cat > "$bundle/README-Mac.txt" <<'TXT'
GroundSurf Seismic RC3 — internal Mac evaluation. Native processing and bundled Python/NumPy; graphical workspace uses an existing browser. No WSL or external scientific Python setup. Advanced imaging is not qualified. This archive is ad-hoc signed, not Developer ID signed or notarized. Do not bypass macOS protections. For internal qualification only.
TXT
mkdir -p macos-dist
archive="$PWD/macos-dist/GroundSurf-Seismic-2.10-RC3-macOS-$arch-INTERNAL.zip"
ditto -c -k --sequesterRsrc --keepParent "$bundle" "$archive"
mkdir qualification/relocated
ditto -x -k "$archive" qualification/relocated
relocated="$PWD/qualification/relocated/GroundSurf-Seismic"
python packaging/qa/native-su-qualification.py --archive qualification/rc3.zip --bin "$relocated/app/seismic-unix/bin" --output macos-dist
python packaging/macos/test-bundle.py "$relocated" macos-dist/service-verification.json
(cd macos-dist; shasum -a 256 *.zip > SHA256SUMS.txt)
