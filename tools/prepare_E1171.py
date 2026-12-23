"""Required invented full-size timing/replay; no target input/frame reads."""
import sys,time,subprocess,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1171 as io
from src.statistics import conditional_count_allocation as u

def invented(N,G):
    rows=[];s=0
    for j in range(G):
        n=N//G+(j<N%G)
        for i in range(n):rows.append(dict(source_index=s+i,locus=f'OWNED{j}.{i+1}',page=f'OWNED{j}',group=f'OWNED{j:03d}',fold=j%5,K=3+(i*7+j*3)%16,analysis_role='owned_fixture'))
        s+=n
    return u.groups(rows)

def main():
    p=subprocess.run([sys.executable,'-B','-X','utf8','-m','unittest','tests.test_conditional_count_allocation','-v'],capture_output=True,text=True,encoding='utf8');assert p.returncode==0,p.stderr
    log='logs/research_run_20261026/E1171_scientific_checks.txt';(R/log).write_text(p.stdout+p.stderr,encoding='utf8')
    times={};records={};sizes=[]
    for phase,oracle in [('producer',False),('auditor',True)]:
        start=time.monotonic();rr={}
        for vi,(N,G) in enumerate([(682,43),(1575,45)]):rr[str(vi)]=u.run(invented(N,G),117199900+vi,oracle=oracle,reps=20)
        times[phase]=time.monotonic()-start;records[phase]=rr
        path=f'results/E1171_preparation/{phase}_invented_records.json.gz';io.write(path,rr,True);sizes.append(len(json.dumps(rr).encode()))
    assert records['producer']==records['auditor'],'All invented counts, rejects, exact scores, RNGstates'
    forecast={p:1.5*(s*1999/20+30) for p,s in times.items()}
    projected=max(sizes)*1999/20
    q=dict(study='E1171',scientific_tests=6,test_log=log,test_log_sha256=io.sha(log),sourcefree=True,all_invented_replay_equal=True,invented_opportunities=2257,invented_groups=88,cohorts_per_view=20,seconds=times,forecast_seconds=forecast,projected_uncompressed_bytes=projected,admission_seconds=240,hard_seconds=300,derived_cap=128*1024**2,feasible=all(s<=240 for s in forecast.values()) and projected<=128*1024**2)
    io.write('data/metadata/E1171_qualification.json',q)
    if not q['feasible']:print('E1171 PARK_COST',q,flush=True);return
    paths=['tools/E1171.py','tools/prepare_E1171.py','src/statistics/conditional_count_allocation.py','tests/test_conditional_count_allocation.py','experiments/E1171_CONDITIONAL_COUNT_ALLOCATION_PROTOCOL.md','experiments/20261031_CYCLE17_COUNT_ALLOCATION_DECISION.md','data/metadata/E1171_ZL_source_history.json','data/metadata/E1171_IT_source_history.json','data/metadata/E1171_qualification.json','data/metadata/folio_split.json',log]
    io.write(io.REG,dict(study='E1171',status='FROZEN_BEFORE_NEW_SOURCE_ACCESS',sources={v:list(s) for v,s in io.SOURCES.items()},passes_per_file=dict(producer=1,auditor=1),bindings={p:io.sha(p) for p in paths},old_scopes_unchanged=True))
    print('E1171 READY',q,flush=True)
if __name__=='__main__':main()
