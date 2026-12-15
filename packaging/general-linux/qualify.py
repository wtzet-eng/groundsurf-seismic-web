"""Check exact public .run and .tar.gz editions under ordinary-user installation."""
import pathlib,hashlib,subprocess,os,tempfile,shutil,json,tarfile,sys
P=pathlib.Path;root=P(__file__).resolve().parents[2];out=P(os.environ['GS_QA_DOWNLOADS']);report=P(os.environ['GS_QA_REPORT']);assert os.getuid()!=0
kind=sys.argv[1]
label={'hydro':'GroundSurf-Hydro-0.1.92-Linux-x64','seismic':'GroundSurf-Seismic-2.10-RC3-Linux-x64'}[kind]
run=out/(label+'.run');archive=out/(label+'.tar.gz')
with tempfile.TemporaryDirectory(prefix='groundsurf-distribution-qa-') as td:
 w=P(td);data=w/'data with spaces';env=dict(os.environ,XDG_DATA_HOME=str(data));app=data/f'groundsurf-{kind}-general-linux';desktop=data/'applications'/(app.name+'.desktop')
 subprocess.run(['sh',str(run)],env=env,check=True)
 assert desktop.is_file();subprocess.run(['desktop-file-validate',str(desktop)],check=True)
 def verify(rootpath,manifest):
  for name,h in manifest.items():
   p=rootpath/name;assert p.is_file() and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==h,name
 manifest=json.loads((app/'.installed-manifest.json').read_text());verify(app,manifest)
 assert subprocess.run(['sh',str(run)],env=env,capture_output=True).returncode!=0
 portable=w/'portable';portable.mkdir()
 with tarfile.open(archive) as t:
  assert all((m.isfile() or m.isdir()) and not m.mode&0o6000 and not P(m.name).is_absolute() and '..' not in P(m.name).parts for m in t)
 subprocess.run(['tar','-xzf',str(archive),'-C',str(portable)],check=True)
 verify(portable/label,manifest)
 engine_tested=False
 if kind=='seismic':
  for mode,base in [('installed',app),('portable',portable/label)]:
   local=base/'app';result=w/f'{mode}-numeric';result.mkdir()
   subprocess.run([sys.executable,str(root/'packaging/qa/native-su-qualification.py'),'--bin',str(local/'seismic-unix/bin'),'--output',str(result)],check=True)
   shutil.copy2(result/'native-su-verification.json',report/f'{kind}-{mode}-numerical.json')
  engine_tested=True
 (app/'user-project.txt').write_text('preserve');(app/'README.txt').write_text('user-edit')
 subprocess.run(['sh',str(app/'uninstall.sh')],env=env,check=True)
 assert (app/'user-project.txt').read_text()=='preserve' and (app/'README.txt').read_text()=='user-edit' and not desktop.exists() and not (app/'launch.sh').exists()
 b=bytearray(run.read_bytes());b[-10]^=1;bad=w/'bad.run';bad.write_bytes(b);assert subprocess.run(['sh',str(bad)],env=dict(env,XDG_DATA_HOME=str(w/'bad')),capture_output=True).returncode!=0
 (report/f'{kind}-compatibility.json').write_text(json.dumps({'application':kind,'installation':True,'portable_payload':True,'uninstall_preserved_files':True,'corrupt_archive_rejected':True,'numerical_regression_installed_and_portable':engine_tested,'python312_available':shutil.which('python3.12') is not None,'gui_tested':False},indent=2))
 print('PASS general Linux installation and portable payload',kind,'numerical regression:',engine_tested)
