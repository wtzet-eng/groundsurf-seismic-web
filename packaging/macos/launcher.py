"""Native offline Seismic service entry point. The UI uses the existing local browser."""
import os,sys,pathlib,argparse,hashlib,json
P=pathlib.Path
assert getattr(sys,'frozen',False)
root=P(sys.executable).resolve().parent
app=root/'app'
parser=argparse.ArgumentParser()
parser.add_argument('--no-browser',action='store_true')
parser.add_argument('--store',type=P)
args=parser.parse_args()
data=args.store or P.home()/'Library/Application Support/GroundSurf/Seismic/runs'
data.mkdir(parents=True,exist_ok=True)
manifest=json.loads((app/'notices/macos-native-binaries.json').read_text())
for name,digest in manifest.items():
    assert hashlib.sha256((app/'seismic-unix/bin'/name).read_bytes()).hexdigest()==digest,name
os.environ['CWPROOT']=str(app/'seismic-unix')
os.environ['GS_ADVANCED_PYTHON']=''
os.chdir(app)
from workspace299.serve import serve
serve(app/'GroundSurf-Seismic-2.10.html',data,open_browser=not args.no_browser)
