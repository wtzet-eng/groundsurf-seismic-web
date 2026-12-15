import hashlib,pathlib,subprocess,urllib.request,zipfile,shutil,tempfile,os
P=pathlib.Path;root=P(__file__).resolve().parents[2];out=root/'dist';out.mkdir(exist_ok=True)
archive=out/'rc3-source.zip';pin='f2943f63a4bacc5680dfbd1fb9d00a144d1d51229961a54cbb6728d1e298feae'
if not archive.exists():
 with urllib.request.urlopen('https://github.com/wtzet-eng/groundsurf-seismic-web/releases/download/v2.10.0-rc.3/GroundSurf-Seismic-2.10-RC3-Ubuntu-x86_64.zip',timeout=60) as r:archive.write_bytes(r.read(16385779))
assert archive.stat().st_size==16385778 and hashlib.sha256(archive.read_bytes()).hexdigest()==pin
with tempfile.TemporaryDirectory() as td:
 p=P(td)/'package';app=p/'usr/lib/groundsurf-seismic';app.mkdir(parents=True)
 with zipfile.ZipFile(archive) as z:
  for i in z.infolist():
   assert i.filename.startswith('GroundSurf-Seismic-2.10-RC3/');rel=pathlib.PurePosixPath(i.filename.split('/',1)[1]);assert not rel.is_absolute() and '..' not in rel.parts
   q=app.joinpath(*rel.parts)
   if i.is_dir():q.mkdir(parents=True,exist_ok=True)
   else:
    q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(z.read(i));q.chmod(0o755 if 'seismic-unix/bin/' in rel.as_posix() or q.suffix=='.sh' else 0o644)
 for line in (app/'notices/native-binaries.sha256').read_text().splitlines():
  digest,name=line.split(maxsplit=1);assert hashlib.sha256((app/'seismic-unix/bin'/P(name).name).read_bytes()).hexdigest()==digest
 d=p/'DEBIAN';d.mkdir();(d/'control').write_text('Package: groundsurf-seismic\nVersion: 2.10.0~rc3-1\nArchitecture: amd64\nMaintainer: GroundSurf release <317638002+wtzet-eng@users.noreply.github.com>\nDepends: libc6, libgcc-s1, python3 (>= 3.11), python3-numpy, xdg-utils\nSuggests: python3.12-venv\nSection: science\nPriority: optional\nDescription: GroundSurf Seismic RC3 native processing research evaluation\n Native Seismic Unix processing with a local browser workspace.\n Optional advanced environment uses the original pinned research setup.\n')
 b=p/'usr/bin';b.mkdir(parents=True);shutil.copy2(root/'packaging/linux/launch.sh',b/'groundsurf-seismic');(b/'groundsurf-seismic').chmod(0o755)
 desk=p/'usr/share/applications';desk.mkdir(parents=True);(desk/'groundsurf-seismic.desktop').write_text('[Desktop Entry]\nType=Application\nName=GroundSurf Seismic\nExec=groundsurf-seismic\nTerminal=true\nCategories=Science;Geoscience;\n')
 docs=p/'usr/share/doc/groundsurf-seismic';docs.mkdir(parents=True);shutil.copy2(app/'notices/LEGAL_STATEMENT',docs/'copyright');(docs/'README.txt').write_text('RC3 original scientific payload. Start groundsurf-seismic; uses a local browser. Data: $XDG_DATA_HOME/GroundSurf/Seismic or ~/.local/share/GroundSurf/Seismic. Optional advanced setup: groundsurf-seismic --setup-advanced (Python 3.12, pinned wheels; internet or wheelhouse). No sudo for ordinary use. Research evaluation.\n')
 subprocess.run(['dpkg-deb','--root-owner-group','--build',str(p),str(out/'groundsurf-seismic_2.10.0~rc3-1_amd64.deb')],check=True)
for p in out.glob('*.deb'):(out/'SHA256SUMS.txt').write_text(hashlib.file_digest(p.open('rb'),'sha256').hexdigest()+'  '+p.name+'\n')
