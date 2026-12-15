import sys,shutil,subprocess,pathlib,hashlib,json
P=pathlib.Path;root=P(__file__).resolve().parents[2];out=root/'payload';out.mkdir();base=P(sys.base_prefix);py=out/'python';py.mkdir();assert sys.platform=='win32' and sys.version_info[:3]==(3,12,10)
for name in ['DLLs','Lib']:shutil.copytree(base/name,py/name,ignore=shutil.ignore_patterns('site-packages','__pycache__','*.pyc'))
for pat in ['python*.exe','python*.dll','vcruntime*.dll','LICENSE.txt']:
 for p in base.glob(pat):shutil.copy2(p,py/p.name)
assert (py/'python312.dll').is_file() and (py/'LICENSE.txt').is_file()
subprocess.run([sys.executable,'-m','pip','--isolated','install','--only-binary=:all:','--require-hashes','--target',str(py/'Lib/site-packages'),'-r',str(root/'packaging/windows/requirements.txt')],check=True)
shutil.copytree(root/'qualification/windows-app',out/'app',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
# Ship redistributable runtime DLLs from the bundled CPython runtime beside the native C executables.
for p in py.glob('vcruntime*.dll'):shutil.copy2(p,out/'app/seismic-unix/bin'/p.name)
notices=out/'app/notices';notices.mkdir(exist_ok=True)
for name in ['LICENSE','LICENSE.md','LICENSE-ZAU.md','src/LEGAL_STATEMENT']:
 p=root/'upstream-su'/name;assert p.is_file(),name;shutil.copy2(p,notices/('MSVC-port-'+p.name))
shutil.copy2(root/'packaging/qa/msvc-source-manifest.json',notices/'msvc-source-manifest.json')
shutil.copy2(root/'packaging/windows/launcher.py',out/'launcher.py')
(out/'GroundSurf-Seismic.marker').write_text('GroundSurf Seismic RC3 Windows x64\n')
(out/'README.txt').write_text('GroundSurf Seismic RC3 native Windows processing evaluation. Bundled Python and NumPy, native Seismic Unix binaries, no WSL or internet runtime setup. Local graphical workspace uses an installed browser; keep the terminal open. Advanced research environment is not qualified for Windows and is disabled. User results remain under LOCALAPPDATA/GroundSurf/SeismicData. Unsigned research evaluation. No security bypass. Upstream port source commit 46c167002199766e9184fcae3ee0729693c08c54.\n',encoding='utf-8')
print('PASS staged native offline runtime')
