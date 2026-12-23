from pathlib import Path
import sys,copy,json,gzip,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP011_io as io
from tools.OP011_preflight import jobs,run
root=io.BASE+'/qualification/preflight_v1';io.local(root).mkdir(parents=True,exist_ok=False);h='a'*64;groups={'data/raw/a':dict(count=2,hashes={h,'b'*64}),'data/raw/b':dict(count=1,hashes={h})}
state=dict(state='READY',real_path=str(R/'OWNED'),size=3,mtime_100ns=10,error_class=None)
rows,n=jobs(groups,lambda p:dict(state));assert n==6 and [r['path']for r in rows]==['data/raw/a','data/raw/b']and rows[0]['claim_count']==2 and rows[0]['expected_SHA256s']==[h,'b'*64]
def refusal(fn):
 try:fn()
 except (AssertionError,ValueError):return
 raise AssertionError('cap accepted')
refusal(lambda:jobs({str(i):groups['data/raw/a']for i in range(10001)},lambda p:state))
refusal(lambda:jobs(groups,lambda p:dict(state,size=16*2**30+1)))
refusal(lambda:jobs({str(i):groups['data/raw/a']for i in range(5)},lambda p:dict(state,size=16*2**30)))
rows,n=jobs(groups,lambda p:dict(state,state='MISSING',size=None,mtime_100ns=None));assert n==0 and all(r['state']=='MISSING'for r in rows)
manifest=root+'/source_manifest.json';value=dict(hashes={'data/raw/OP011_OWNED_MISSING_A':h},frozen_input_hash_checks={'data/raw/OP011_OWNED_MISSING_A':'b'*64,'data/raw/../unsafe':h});io.write(manifest,value);inv=dict(manifests=[dict(path=manifest,bytes=io.local(manifest).stat().st_size,SHA256=io.sha(manifest))]);out=run(inv,root+'/run');assert out['claims']==2 and out['issues']==1 and out['unique_literal_raw_paths']==1 and out['conflicting_historical_hash_paths']==1 and out['source_bytes_to_hash_per_engine']==0 and out['raw_source_hashes_started']==0
with gzip.open(io.local(root+'/run/A_claims.jsonl.gz'),'rb')as z:claims=[json.loads(x)for x in z]
assert len(claims)==2 and {r['field']for r in claims}=={'hashes','frozen_input_hash_checks'}
bad=copy.deepcopy(inv);bad['manifests'][0]['SHA256']='c'*64;refusal(lambda:run(bad,root+'/bad_manifest_hash'))
pins=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*OP011*')if p.is_file()]+[p.relative_to(R).as_posix()for p in io.local(root).rglob('*')if p.is_file()]+['data/metadata/OP011_selector_qualification.json','experiments/OP011_STAGE_PRESENTATION_ADDENDUM.md']
io.write('data/metadata/OP011_preflight_qualification.json',dict(utc=io.now(),status='PASS',owned_cases=8,bindings={p:io.sha(p)for p in sorted(set(pins))},actual_report_manifest_parses=0,existing_raw_source_hashes_started=0));print('OP011 preflight whole-ledger/cap/conflict/missing/metadata identity qualification PASS; existing raw hashes0.')
