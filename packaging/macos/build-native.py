"""Compile the exact Linux-qualified SU source inventory for native macOS."""
import hashlib,json,pathlib,subprocess,tarfile,sys,platform,os,concurrent.futures
P=pathlib.Path;root=P(__file__).resolve().parents[2];spec=json.loads((root/'packaging/macos/source-manifest.json').read_text());out=root/'qualification/macos-native';out.mkdir(parents=True);source=out/'source';source.mkdir();binroot=out/'bin';binroot.mkdir();libroot=out/'lib';libroot.mkdir()
with tarfile.open(root/'packaging/macos/su44r28-source-subset.tar.gz') as t:
 assert set(t.getnames())==set(spec['files'])
 for m in t:
  assert m.isfile() and '..' not in P(m.name).parts and not P(m.name).is_absolute();b=t.extractfile(m).read();assert hashlib.sha256(b).hexdigest()==spec['files'][m.name];p=source/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
cc=os.environ.get('CC','clang');flags=['-std=gnu99','-O0','-DCWP_LITTLE_ENDIAN','-I'+str(source/'include')]
if sys.platform=='darwin': flags+=['-arch',platform.machine(),'-Wno-deprecated-non-prototype','-Wno-implicit-function-declaration','-Wno-int-conversion']
def run(cmd):subprocess.run(cmd,check=True,cwd=out)
for name,files in spec['libraries'].items():
 objdir=out/name;objdir.mkdir();objs=[]
 for f in files:
  obj=objdir/(P(f).stem+'.o');run([cc,*flags,'-c',str(source/f),'-o',str(obj)]);objs.append(str(obj))
 run(['ar','rcs',str(libroot/(name+'.a')),*objs])
for name,f in spec['programs'].items():
 run([cc,*flags,str(source/f),'-L'+str(libroot),'-lsu','-lpar','-lcwp','-lm','-o',str(binroot/name)]);print('BUILT',name,flush=True)
 if sys.platform=='darwin':run(['lipo',str(binroot/name),'-verify_arch',platform.machine()])
print('PASS original native source build')
