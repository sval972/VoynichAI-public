"""Fetch a bounded public ZIP byte range; never reconstruct or download the full archive."""
import sys,subprocess,re
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha
name,span=sys.argv[1:3];kind=sys.argv[3] if len(sys.argv)>3 else 'document';assert Path(name).name==name and kind in ['document','annotation','image'];assert re.fullmatch(r'(?:[0-9]+-[0-9]+|-[0-9]+)',span)
cap=int(span[1:]) if span.startswith('-') else int(span.split('-')[1])-int(span.split('-')[0])+1
assert 0<cap<=(10000000 if kind=='image' else 20000000)
mp=ROOT/'data/metadata/E083_acquisition.json';m=load(mp);assert len(m['attempts'])<48 and m['body_bytes']+cap<=100000000
if kind=='annotation':assert sum(r['candidate']=='BIBLIA' and r['kind']=='annotation' for r in m['attempts'])<2
if kind=='image':assert sum(r['kind']=='image' for r in m['attempts'])<2
raw=ROOT/'data/raw/E083_sources';p=raw/name;h=raw/(name+'.headers');assert not p.exists() and not h.exists();url='https://zenodo.org/records/5167263/files/BiblIA_dataset.zip?download=1'
r=dict(candidate='BIBLIA',kind=kind,name=name,url=url,range=span,started_utc=datetime.now(timezone.utc).isoformat(),byte_cap=cap,fetcher='tools/fetch_biblia_range_v2.py',fetcher_sha256=sha('tools/fetch_biblia_range_v2.py'));m['attempts'].append(r);dump(mp,m)
try:
 q=subprocess.run(['curl.exe','--location','--range',span,'--max-time','45','--connect-timeout','15','--max-filesize',str(cap),'--silent','--show-error','--dump-header',str(h),'--output',str(p),'--write-out','%{http_code} %{url_effective}',url],cwd=ROOT,capture_output=True,text=True,timeout=55);r.update(exit_code=q.returncode,response=q.stdout,error=q.stderr)
except Exception as e:r['error']=repr(e)
for label,fp in [('body',p),('headers',h)]:
 if fp.exists():r[label]=dict(path=fp.relative_to(ROOT).as_posix(),bytes=fp.stat().st_size,sha256=sha(fp))
m['body_bytes']+=r.get('body',{}).get('bytes',0);r['finished_utc']=datetime.now(timezone.utc).isoformat();dump(mp,m);print(r,flush=True)
assert r.get('exit_code')==0 and r.get('response','').startswith('206 ') and p.stat().st_size==cap,'Range acquisition failed; preserve and stop route.'
content=re.findall(r'(?im)^content-range:\s*bytes ([0-9]+)-([0-9]+)/([0-9]+)',h.read_text());assert content;first,last,total=map(int,content[-1]);assert last-first+1==cap
if span.startswith('-'):assert last==total-1
else:assert (first,last)==tuple(map(int,span.split('-')))
