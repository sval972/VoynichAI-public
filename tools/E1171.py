"""New minimal TRAIN source scope and conditional allocation audit."""
from pathlib import Path
import sys,json,gzip,hashlib,time
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics import conditional_count_allocation as u
REG='data/metadata/E1171_preregistration.json';OUT='results/E1171'
SOURCES={
'ZL_EVA':('results/E1155/v1/ZL_EVA/length_frame.json.gz','7a9ba663f3a1878c47ea1d3cc66a1c4a255b382992871a8ab36138b68b801635'),
'IT_EVA':('results/E1155/v1/IT_EVA/length_frame.json.gz','a7d88ad850623b5fe98f4e27ef373147498b8caec6fcd2152a553f68995b1a69')}
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def check(bindings):
    for p,h in bindings.items():assert sha(p)==h,p
def write(p,d,z=False):
    q=R/p;q.parent.mkdir(parents=True,exist_ok=True);b=(json.dumps(d,sort_keys=True,indent=None if z else 2)+'\n').encode('utf8')
    with q.open('xb') as f:f.write(gzip.compress(b,mtime=0) if z else b)
def readgz(p):return json.loads(gzip.decompress((R/p).read_bytes()))
def authorize():
    reg=load(REG);check(reg['bindings']);assert reg['sources']=={v:list(s) for v,s in SOURCES.items()}
    assert reg['passes_per_file']==dict(producer=1,auditor=1);return reg
def project(packet,split,view):
    rows=[];seen=set();loci=set()
    for r in packet['rows']:
        assert r['analysis_role']=='train' and split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages']
        assert type(r['K']) is int and 3<=r['K']<=64 and type(r['source_index']) is int and r['source_index']>=0
        assert type(r['fold']) is int and 0<=r['fold']<5
        assert r['source_index'] not in seen and r['locus'] not in loci;seen.add(r['source_index']);loci.add(r['locus'])
        rows.append({k:r[k] for k in ('source_index','locus','page','group','fold','K','analysis_role')})
    assert (len(rows),len({r['group'] for r in rows}))=={'ZL_EVA':(682,43),'IT_EVA':(1575,45)}[view]
    return rows
def source(phase,view):
    assert phase in ('producer','auditor') and view in SOURCES;path,h=SOURCES[view]
    write(f'{OUT}/{phase}_{view}_source_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),source=path,sha256=h,new_scope='E1171',old_scopes_unchanged=True))
    b=(R/path).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==h
    raw=gzip.decompress(b);assert len(raw)<=64*1024**2
    return json.loads(raw)

def main(audit=False):
    start=time.monotonic();authorize();phase='auditor' if audit else 'producer'
    if audit:check(load(f'{OUT}/production_freeze.json')['bindings'])
    def budget():
        assert time.monotonic()-start<300,'Frozen hard phase cap'
        assert sum(p.stat().st_size for p in (R/OUT).rglob('*') if p.is_file())<128*1024**2,'Frozen storage cap'
    try:
        split=load('data/metadata/folio_split.json');frames={};supports={};results={}
        for view in SOURCES:
            frames[view]=u.groups(project(source(phase,view),split,view));supports[view]=u.support(frames[view]);budget()
        if not all(s['ready'] for s in supports.values()):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,(view,gs) in enumerate(frames.items()):
                result=u.run(gs,1171000+vi,oracle=audit,budget=budget);path=f'{OUT}/v1/{view}/conditional_cohorts.json.gz'
                if audit:assert result==readgz(path),'Independent accepted/rejected tallies, exact group/aggregate stats and RNG'
                else:write(path,result,True)
                results[view]=result;budget();print(phase,view,result['comparison'],'seconds',round(time.monotonic()-start,3),flush=True)
        if results:outcome=u.decision(results)
        summary=dict(outcome=outcome,support=supports,configurations={v:r['comparison'] for v,r in results.items()},newfit=False,all_original_groups_kept=True,conditional_observed_totals_supplied=True)
        receipt=dict(outcome=outcome,seconds=time.monotonic()-start,groups=sum(len(gs) for gs in frames.values()),lines=sum(g['N'] for gs in frames.values() for g in gs),cohorts=sum(len(r['cohorts']) for r in results.values()),rejected_proposals=sum(len(x['vectors']) for r in results.values() for c in r['cohorts'] for x in c['rejected']),new_source_passes=2)
        if audit:
            assert summary==load(f'{OUT}/v1/summary.json');write(f'{OUT}/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{OUT}/v1/summary.json',summary);write(f'{OUT}/v1/complete.json',receipt)
            write(f'{OUT}/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/f'{OUT}/v1').rglob('*') if p.is_file()}))
        budget();print('E1171',phase,outcome,flush=True)
    except BaseException as e:
        write(f'{OUT}/{phase}_original_failure.json',dict(type=type(e).__name__,message=str(e),seconds=time.monotonic()-start,original_partial=True,remaining_passes_retired=True));raise
if __name__=='__main__':main(audit='--audit' in sys.argv)
