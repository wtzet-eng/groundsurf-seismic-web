"""Exercise the adapted application service, session boundaries and actual SU conditioning."""
import base64,hashlib,io,json,os,pathlib,re,subprocess,sys,tempfile,urllib.request,urllib.error,zipfile,struct
import numpy as np
P=pathlib.Path;root=P(__file__).resolve().parents[2];out=root/'qualification';out.mkdir(parents=True,exist_ok=True);app=P(os.environ.get('GS_SEISMIC_APP',str(out/'windows-app'))).resolve();assert sys.platform=='win32'
manifest=json.loads((app/'seismic-unix/windows-binary-manifest.json').read_text())
for name,h in manifest.items():assert hashlib.sha256((app/'seismic-unix/bin'/name).read_bytes()).hexdigest()==h
with tempfile.TemporaryDirectory(prefix='gs-seismic-windows-') as tmp:
 work=P(tmp);env=dict(os.environ,CWPROOT=str(app/'seismic-unix'),GS_ADVANCED_PYTHON='',PYTHONDONTWRITEBYTECODE='1');env.pop('PYTHONPATH',None)
 log=work/'service.log'
 with log.open('wb') as err:
  p=subprocess.Popen([sys.executable,'-I','-X','utf8',str(app/'workspace299/serve.py'),'--app',str(app/'GroundSurf-Seismic-2.10.html'),'--store',str(work/'runs')],cwd=app,env=env,stdout=subprocess.PIPE,stderr=err,text=True)
  try:
   url=p.stdout.readline().strip();assert url.startswith('http://127.0.0.1:'),(url,log.read_text(errors='replace'))
   with urllib.request.urlopen(url,timeout=10) as r:html=r.read().decode();assert r.status==200
   token=re.search(r'name="local-su-session" content="([^"]+)"',html)[1]
   raw=(app/'examples/tutorial/Tutorial-survey.su').read_bytes();stride=3240;rows=[raw[i:i+stride] for i in range(0,len(raw),stride)];ffid=struct.unpack_from('<i',rows[0],8)[0];rows=[r for r in rows if struct.unpack_from('<i',r,8)[0]==ffid];channels=[struct.unpack_from('<i',r,12)[0] for r in rows];samples=b''.join(r[240:] for r in rows);headers=b''.join(r[:240] for r in rows)
   req={'ns':750,'dt_us':2000,'record':ffid,'channels':channels,'indices':list(range(1,len(rows)+1)),'evidence':hashlib.sha256(raw).hexdigest(),'samples':base64.b64encode(samples).decode(),'headers':base64.b64encode(headers).decode(),'steps':[{'kind':'scale','values':[2],'enabled':True}]}
   body=json.dumps(req).encode();headers={'Content-Type':'application/json','Origin':url.rstrip('/'),'X-GroundSurf-Session':token}
   def post(h):return urllib.request.urlopen(urllib.request.Request(url+'condition',data=body,headers=h),timeout=90)
   try:post({'Content-Type':'application/json','Origin':url.rstrip('/')});raise AssertionError('unauthenticated request accepted')
   except urllib.error.HTTPError as e:assert e.code==403
   with post(headers) as r:result=json.load(r)
   assert re.fullmatch('[0-9a-f]{32}',result['id'])
   with urllib.request.urlopen(urllib.request.Request(url+'runs/'+result['id'],headers={'X-GroundSurf-Session':token}),timeout=10) as r:payload=r.read()
   with zipfile.ZipFile(io.BytesIO(payload)) as z:
    raw_out=z.read('result.su');assert len(raw_out)==len(rows)*stride
    actual=np.concatenate([np.frombuffer(raw_out[i+240:i+stride],dtype='<f4') for i in range(0,len(raw_out),stride)])
    np.testing.assert_allclose(actual,2*np.frombuffer(samples,dtype='<f4'),rtol=1e-6,atol=1e-7)
   print('PASS native Windows RC3 service, authentication, gain, result archive and source evidence')
   (out/'windows-app-verification.json').write_text(json.dumps({'native_service':True,'unauthenticated_rejected':True,'gain_exact_within_tolerance':True,'result_archive':True,'advanced_qualified':False,'installer_qualified':False},indent=2))
  finally:
   p.terminate();p.wait(timeout=10)
