"""Exercise exact release SU tools without a browser or external datasets."""
import argparse,csv,hashlib,json,os,pathlib,re,struct,subprocess,tempfile,urllib.request,zipfile
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[2]
PIN='f2943f63a4bacc5680dfbd1fb9d00a144d1d51229961a54cbb6728d1e298feae'
URL='https://github.com/wtzet-eng/groundsurf-seismic-web/releases/download/v2.10.0-rc.3/GroundSurf-Seismic-2.10-RC3-Ubuntu-x86_64.zip'
TOOLS='segyhdrs segyread segywrite sudipfilt sufilter sugain sumigps sumute sunmo supef susort sustack sustatic sustolt suvelan suwind'.split()
def sha(data):return hashlib.sha256(data).hexdigest()
def parse(raw):
    n=0; headers=[]; samples=[]
    while n<len(raw):
        h=raw[n:n+240];assert len(h)==240
        ns,dt=struct.unpack_from('<HH',h,114);assert ns==750 and dt==2000
        hcdp,=struct.unpack_from('<i',h,20);off,=struct.unpack_from('<i',h,36)
        n+=240;data=raw[n:n+4*ns];assert len(data)==4*ns;n+=4*ns
        headers.append((hcdp,off,ns,dt));samples.append(np.frombuffer(data,dtype='<f4').copy())
    a=np.stack(samples);assert np.isfinite(a).all();return np.array(headers,dtype=np.int64),a
def run(binroot,tool,params,data,work):
    p=binroot/(tool+('.exe' if os.name=='nt' else ''))
    env=dict(os.environ,CWPROOT=str(binroot.parent),LC_ALL='C')
    # SU sorting requires seekable input, as in the actual desktop adapter.
    source=work/(tool+"-input.su");target=work/(tool+"-output.su");source.write_bytes(data)
    with source.open("rb") as inp,target.open("wb") as out:
        r=subprocess.run([str(p),*params],stdin=inp,stdout=out,stderr=subprocess.PIPE,timeout=60,cwd=work,env=env)
    assert r.returncode==0,(tool,r.stderr.decode(errors="replace"));result=target.read_bytes();assert result,tool;return result
def main():
    a=argparse.ArgumentParser();a.add_argument('--archive',type=pathlib.Path);a.add_argument('--bin',type=pathlib.Path);a.add_argument('--record-reference',action='store_true');a.add_argument('--output',type=pathlib.Path,default=ROOT/'qualification');args=a.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    archive=args.archive or args.output/'rc3.zip'
    if not args.archive:
        with urllib.request.urlopen(URL,timeout=45) as r:raw=r.read(16385779)
        assert len(raw)==16385778;archive.write_bytes(raw)
    assert sha(archive.read_bytes())==PIN
    with tempfile.TemporaryDirectory(prefix='gs-seismic-qa-') as td:
        work=pathlib.Path(td)
        with zipfile.ZipFile(archive) as z:
            prefix='GroundSurf-Seismic-2.10-RC3/'
            for i in z.infolist():
                assert i.filename.startswith(prefix) and '..' not in pathlib.PurePosixPath(i.filename).parts
                z.extract(i,work)
            base=work/prefix; data=(base/'examples/tutorial/Tutorial-survey.su').read_bytes()
        binroot=args.bin.resolve() if args.bin else base/'seismic-unix/bin'
        for tool in TOOLS:
            p=binroot/(tool+('.exe' if os.name=='nt' else ''));assert p.is_file(),tool
            if not args.bin:p.chmod(0o755)
        if not args.bin:
            for line in (base/'notices/native-binaries.sha256').read_text().splitlines():
                digest,name=line.split(maxsplit=1);name=pathlib.PurePosixPath(name).name;assert sha((binroot/name).read_bytes())==digest,name
        h,x=parse(data);assert x.shape==(189,750)
        gain=run(binroot,'sugain',['scale=2'],data,work);gh,gx=parse(gain);np.testing.assert_array_equal(gh,h);np.testing.assert_allclose(gx,2*x,rtol=1e-6,atol=1e-7)
        filt=run(binroot,'sufilter',['f=5,10,60,80','amps=0,1,1,0'],data,work);fh,fx=parse(filt);np.testing.assert_array_equal(fh,h)
        # The raw teaching survey deliberately has no CMP or offset headers.
        # Apply its separate, hash-linked, synthetic geometry before NMO.
        rows=list(csv.DictReader((base/'examples/tutorial/Tutorial-geometry.csv').read_text().splitlines()))
        assert len(rows)==len(x)
        assigned=bytearray(data)
        for i,row in enumerate(rows):
            assert row['evidence_sha256']==sha(data) and int(row['trace_index'])==i+1 and row['unit']=='m' and row['role']=='live'
            sx,gx=float(row['sx']),float(row['gx']);assert float(row['sy'])==float(row['gy'])==0
            cdp=(sx+gx)/80;offset=gx-sx;assert cdp.is_integer() and offset.is_integer()
            struct.pack_into('<i',assigned,i*3240+20,int(cdp));struct.pack_into('<i',assigned,i*3240+36,int(offset))
        sortedraw=run(binroot,'susort',['cdp','offset'],bytes(assigned),work);sh,sx=parse(sortedraw);assert len(sx)==189;assert list(map(tuple,sh[:,:2]))==sorted(map(tuple,sh[:,:2]))
        nmo=run(binroot,'sunmo',['vnmo=2000','smute=1.5','lmute=0','sscale=0'],sortedraw,work);nh,nx=parse(nmo);assert nx.shape==x.shape;np.testing.assert_array_equal(nh,sh)
        stack=run(binroot,'sustack',['key=cdp','normpow=1'],nmo,work);th,tx=parse(stack);assert tx.shape==(21,750);np.testing.assert_array_equal(th[:,0],np.arange(10,31))
        arrays=dict(filter_headers=fh,filter_samples=fx,nmo_headers=nh,nmo_samples=nx,stack_headers=th,stack_samples=tx)
        reference=ROOT/'packaging/qa/linux-reference.npz'
        comparisons={}
        if args.record_reference:
            assert os.name!='nt' and args.bin is None
            np.savez_compressed(reference,**arrays)
        with np.load(reference,allow_pickle=False) as ref:
            for k,v in arrays.items():
                if k.endswith('headers'):np.testing.assert_array_equal(v,ref[k])
                else:np.testing.assert_allclose(v,ref[k],rtol=2e-5,atol=2e-6)
                comparisons[k]=float(np.max(np.abs(v-ref[k])))
        report=dict(archive_sha256=PIN,tool_inventory=TOOLS,tools_executed=['sugain','sufilter','susort','sunmo','sustack'],traces=189,samples=750,stack_traces=21,max_abs_differences=comparisons,relative_tolerance=2e-5,absolute_tolerance=2e-6,reference_sha256=sha(reference.read_bytes()),native_gui_qualified=False)
        (args.output/'native-su-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
        print('PASS native SU conditioning, sorting, NMO and stack regression')
if __name__=='__main__':main()
