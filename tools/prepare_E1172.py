"""Full-size invented anchor fit/score/bootstrap qualification; no query data."""
import sys,time,subprocess,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
import numpy as np
from tools import E1172 as e
from src.statistics import within_word_anchor as u

def invented(N,G,W,seed):
    rng=np.random.Generator(np.random.PCG64(seed));rows=[];cursor=0
    for i in range(N):
        k=W//N+(i<W%N);words=[]
        for _ in range(k):
            length=5+int(rng.integers(0,2));words.append(''.join(u.ALPHABET[int(x)] for x in rng.integers(0,len(u.ALPHABET),size=length)))
        g=i%G;rows.append(dict(source_index=i,locus=f'OWNED{g}.{i}',page=f'OWNED{g}',group=f'OWNED{g:03d}',fold=g%5,line=' '.join(words),K=k,glyphs=sum(map(len,words))))
    assert sum(r['K'] for r in rows)==W;return rows

def main():
    p=subprocess.run([sys.executable,'-B','-X','utf8','-m','unittest','tests.test_within_word_anchor','-v'],capture_output=True,text=True,encoding='utf8');assert p.returncode==0,p.stderr
    log='logs/research_run_20261026/E1172_scientific_checks.txt';(R/log).write_text(p.stdout+p.stderr,encoding='utf8')
    inputs=[invented(682,43,5682,117299900),invented(1575,45,14251,117299901)]
    e.write('results/E1172_preparation/invented_frames.json.gz',inputs,True)
    records={};seconds={};sizes={}
    for phase,audit in [('producer',False),('auditor',True)]:
        start=time.monotonic();result={}
        for vi,rows in enumerate(inputs):
            events,words,vocab=u.events(rows,oracle=audit);pred,fit=u.predict(events,words,vocab,audit);summary=u.summarize(pred,{r['group'] for r in rows},117299910+vi,audit)
            result[str(vi)]=dict(events=events,words=words,predictions=pred,fits=fit,summary=summary)
        seconds[phase]=time.monotonic()-start;records[phase]=result;sizes[phase]=len(json.dumps(result).encode());e.write(f'results/E1172_preparation/{phase}_invented_records.json.gz',result,True)
        print('E1172 invented',phase,round(seconds[phase],3),'bytes',sizes[phase],flush=True)
    e.near_tree(json.loads(json.dumps(records['producer'])),json.loads(json.dumps(records['auditor'])))
    forecast={p:1.5*(s+30) for p,s in seconds.items()};projected=max(sizes.values())
    q=dict(study='E1172',scientific_tests=6,test_log=log,test_log_sha256=e.sha(log),sourcefree_fullsize=True,original_fixture_corrections='data/metadata/E1172_prefreeze_fixture_corrections.json',invented_lines=2257,invented_words=19933,invented_groups=88,full_10foldfits_predictions_bootstrap_audited=True,seconds=seconds,forecast_seconds=forecast,projected_JSON_bytes=projected,admission_seconds=240,hard_seconds=300,cap=128*1024**2,feasible=all(x<=240 for x in forecast.values()) and projected<=128*1024**2)
    e.write('data/metadata/E1172_qualification.json',q)
    if not q['feasible']:print('E1172 PARK_COST',q,flush=True);return
    paths=['src/statistics/within_word_anchor.py','tools/E1172.py','tools/prepare_E1172.py','tests/test_within_word_anchor.py','tools/E1171.py','tools/audit_E1141.py','experiments/E1172_WITHIN_WORD_ANCHOR_PROTOCOL.md','experiments/20261031_CYCLE17_WORD_ANCHOR_DECISION.md','data/metadata/E1172_ZL_source_history.json','data/metadata/E1172_IT_source_history.json','data/metadata/E1172_qualification.json','data/metadata/E1172_prefreeze_fixture_corrections.json','data/metadata/folio_split.json',log]
    e.write(e.REG,dict(study='E1172',status='FROZEN_BEFORE_NEW_QUERY_ACCESS',sources={v:list(s) for v,s in e.SOURCES.items()},passes_per_file=dict(producer=1,auditor=1),bindings={p:e.sha(p) for p in paths},old_scopes_unchanged=True))
    print('E1172 READY',q,flush=True)
if __name__=='__main__':main()
