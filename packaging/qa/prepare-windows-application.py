"""QA-only native Windows adapter of the exact published RC3 workspace."""
import hashlib,json,pathlib,re,shutil,urllib.request,zipfile,os
P=pathlib.Path;root=P(__file__).resolve().parents[2];out=root/'qualification';out.mkdir(exist_ok=True)
archive=out/'rc3.zip';pin='f2943f63a4bacc5680dfbd1fb9d00a144d1d51229961a54cbb6728d1e298feae'
if not archive.exists():
 with urllib.request.urlopen('https://github.com/wtzet-eng/groundsurf-seismic-web/releases/download/v2.10.0-rc.3/GroundSurf-Seismic-2.10-RC3-Ubuntu-x86_64.zip',timeout=60) as r: archive.write_bytes(r.read(16385779))
assert archive.stat().st_size==16385778 and hashlib.sha256(archive.read_bytes()).hexdigest()==pin
src=out/'windows-app';src.mkdir()
with zipfile.ZipFile(archive) as z:
 for item in z.infolist():
  prefix='GroundSurf-Seismic-2.10-RC3/';assert item.filename.startswith(prefix)
  rel=P(item.filename[len(prefix):]);assert not rel.is_absolute() and '..' not in rel.parts
  if not rel.parts or rel.parts[0]=='seismic-unix':continue
  q=src/rel
  if item.is_dir():q.mkdir(parents=True,exist_ok=True)
  else:
   q.parent.mkdir(parents=True,exist_ok=True)
   with z.open(item) as a,q.open('wb') as b:shutil.copyfileobj(a,b)
binroot=src/'seismic-unix/bin';binroot.mkdir(parents=True)
for p in (out/'msvc/bin').glob('*.exe'):shutil.copy2(p,binroot/p.name)
assert len(list(binroot.glob('*.exe')))==16
hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(binroot.glob('*.exe'))}
(src/'seismic-unix/windows-binary-manifest.json').write_text(json.dumps(hashes,indent=2))
# Preserve Linux behavior and scientific logic. Change executable lookup and subprocess environment only.
p=src/'engine/native.py';s=p.read_text(encoding="utf-8");anchor='\n\ndef digest(path):';assert s.count(anchor)==1
s=s.replace(anchor,'''\n\ndef native_binary(tool):
    if tool not in {'segyhdrs','segyread','segywrite','sudipfilt','sufilter','sugain','sumigps','sumute','sunmo','supef','susort','sustack','sustatic','sustolt','suvelan','suwind'}:
        raise ValueError('Unsupported native tool')
    return SU_ROOT / 'bin' / (tool + ('.exe' if os.name == 'nt' else ''))


def native_environment():
    env={'CWPROOT':str(SU_ROOT),'PATH':'/usr/bin:/bin','LC_ALL':'C'}
    if os.name == 'nt':
        system=Path(os.environ['SystemRoot']).resolve(strict=True)
        env.update(SystemRoot=str(system),WINDIR=str(system),PATH=str(system/'System32'))
        for k in ('TEMP','TMP'):
            if k in os.environ:env[k]=os.environ[k]
    return env


def digest(path):''');s=s.replace('SU_ROOT / "bin" / tool','native_binary(tool)').replace('{"CWPROOT": str(SU_ROOT), "PATH": "/usr/bin:/bin", "LC_ALL": "C"}','native_environment()');p.write_text(s,encoding="utf-8")
changed=['engine/native.py']
for p in src.rglob('*.py'):
 if p.relative_to(src).as_posix()=='engine/native.py' or 'tests' in p.parts:continue
 s=p.read_text(encoding="utf-8");old=s
 s=re.sub(r'SU_ROOT\s*/\s*"bin"\s*/\s*(tool|"segyread")',r'native_binary(\1)',s)
 s=re.sub(r'\bBIN\s*/\s*(argv\[0\]|args\[0\]|tool|"(?:su\w+|segy\w+)")',r'native_binary(\1)',s)
 s=re.sub(r'\{"CWPROOT":\s*str\(SU_ROOT\),\s*"PATH":\s*"/usr/bin:/bin",\s*"LC_ALL":\s*"C"\}', 'native_environment()',s)
 if s!=old:
  # Insert after module docstring and any future imports, without changing code order.
  import ast
  tree=ast.parse(s);i=0
  for node in tree.body:
   if isinstance(node,ast.Expr) and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str) or isinstance(node,ast.ImportFrom) and node.module=='__future__':i=node.end_lineno
   else:break
  lines=s.splitlines(keepends=True)
  if p.relative_to(src).as_posix()=='workspace299/serve.py':
   i=next(j+1 for j,line in enumerate(lines) if line.startswith('sys.path.insert('))
  lines.insert(i,'from engine.native import native_binary, native_environment\n');p.write_text(''.join(lines),encoding='utf-8');changed.append(p.relative_to(src).as_posix())
# Keep advanced environment explicitly unavailable until independently qualified on Windows.
for p in src.rglob('*.py'):
 if 'tests' not in p.parts:compile(p.read_text(encoding="utf-8"),str(p),'exec')
(src/'WINDOWS-EVALUATION.json').write_text(json.dumps({'base_archive_sha256':pin,'adapter_files':changed,'native_binary_sha256':hashes,'advanced_windows_qualified':False,'installer_qualified':False},indent=2))
print('PASS staged exact RC3 workspace with explicit Windows platform adapter:',changed)
