"""Compile only manifest-pinned SU code in a disposable Windows QA runner."""
import hashlib,json,os,pathlib,subprocess,sys,shutil
P=pathlib.Path;root=P(__file__).resolve().parents[2];spec=json.loads((root/'packaging/qa/msvc-source-manifest.json').read_text());source=root/'upstream-su';out=root/'qualification'/'msvc';out.mkdir(parents=True,exist_ok=True);inc=out/'include';inc.mkdir();binroot=out/'bin';binroot.mkdir();libroot=out/'lib';libroot.mkdir();assert sys.platform=='win32'
for name,expected in spec['files'].items():
 p=source/name;b=p.read_bytes();normalized=b.replace(b'\r\n',b'\n');assert any(hashlib.sha1(b'blob '+str(len(x)).encode()+b'\0'+x).hexdigest()==expected for x in (b,normalized)),name
 if name.startswith('include/'):
  q=inc/P(name).relative_to('include');q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
flags=['/nologo','/W3','/Od','/MD','/TC','/std:c11','/D_CRT_SECURE_NO_WARNINGS','/D_CRT_NONSTDC_NO_WARNINGS','/D_FILE_OFFSET_BITS=64','/DCWP_LITTLE_ENDIAN','/I'+str(inc),'/I'+str(inc/'win32_compat'),'/I'+str(inc/'Dct')]
def run(args):
 p=subprocess.run(args,cwd=out,check=False);assert p.returncode==0,(args[0],args[-1],p.returncode)
for name,files in spec['libraries'].items():
 objs=out/name;objs.mkdir();built=[]
 for file in files:
  obj=objs/(P(file).stem+'.obj');assert not obj.exists();run(['cl',*flags,'/c',str(source/file),'/Fo'+str(obj)]);built.append(str(obj))
 run(['lib','/nologo','/OUT:'+str(libroot/(name+'.lib')),*built])
for name,file in spec['programs'].items():
 run(['cl',*flags,str(source/file),'/Fo'+str(out/(name+'.obj')),'/link','/nologo','/LIBPATH:'+str(libroot),'libsu.lib','libpar.lib','libcwp.lib','libwin32compat.lib','ws2_32.lib','/OUT:'+str(binroot/(name+'.exe'))]);print('BUILT',name,flush=True)
assert len(list(binroot.glob('*.exe')))==16
print('PASS source-pinned MSVC build of 16 SU tools; numerical qualification required')
