"""Start the local seismic processing service with the bundled native Windows engine."""
import os,sys,pathlib
root=pathlib.Path(__file__).resolve().parent;app=root/'app';data=pathlib.Path(os.environ['LOCALAPPDATA'])/'GroundSurf'/'SeismicData'/'runs';data.mkdir(parents=True,exist_ok=True)
os.environ['CWPROOT']=str(app/'seismic-unix');os.environ['GS_ADVANCED_PYTHON']='';sys.path.insert(0,str(app));os.chdir(app)
from workspace299.serve import serve
print('GroundSurf Seismic RC3 — native Windows processing, local browser workspace. Keep this window open. Ctrl+C stops the local service.',flush=True)
serve(app/'GroundSurf-Seismic-2.10.html',data,open_browser=True)
