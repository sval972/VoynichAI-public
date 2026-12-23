from pathlib import Path
import sys,gzip,json,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E368_label_prose_graph import assess,pairing,occurrences,graph,rank,summary
reg=load('data/metadata/E368_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests',pattern='test_E368_label_prose_graph.py'));assert test.wasSuccessful() and test.testsRun==13
O=Path('results/E368/v1');assert not O.exists();O.mkdir(parents=True)
dump(O/'fixtures.json',dict(tests=13,failures=0,errors=0));start=time.perf_counter()
with gzip.open(reg['TRAIN_ledger'],'rt',encoding='utf-8') as f:rows=[json.loads(line) for line in f]
split=load('data/metadata/folio_split.json')
for r in rows:assert r['split']=='train' and r['source_id'] in ('ZL','IT') and split[r['folio_group']]['split']=='train'
pairs=pairing(rows);savegz(O/'all_paired_locus_ledger.jsonl.gz',pairs);graphs={};checkpoints=[]
selected={s:[r for r in rows if r['source_id']==s] for s in ('ZL','IT')}
selected['PAIR']=[p['ZL']['row'] for p in pairs if p['corroborated']]
eligibility={r['group']:r['eligible_train'] for r in load('results/E329/v1/group_eligibility.json')}
for s,rs in selected.items():
    es=occurrences(rs,s);ns=graph(es);graphs[s]=ns;savegz(O/(s+'_all_surface_nodes.jsonl.gz'),ns)
    ranked=rank(ns);dump(O/(s+'_candidate_rank.json'),[dict(rank=i+1,**{k:v for k,v in n.items() if k!='incidence'},E329_eligible_groups=[g for g in n['total_groups'] if eligibility.get(g,False)]) for i,n in enumerate(ranked)])
    checkpoints.append(dict(cohort=s,loci=len(rs),incidence=len(es),types=len(ns),seconds=time.perf_counter()-start));dump(O/'checkpoints.json',checkpoints)
    assert time.perf_counter()-start<=reg['math_seconds_cap']
res=summary(rows,pairs,graphs);dump(O/'summary.json',res)
pred=dict(G1='PENDING_INDEPENDENT',G2='PASS' if res['cohorts']['PAIR']['candidate_types']>=10 else 'FAIL',G3='PASS' if res['cohorts']['PAIR']['candidate_complete_single_label_types']>=5 else 'FAIL');dump(O/'predictions.json',pred)
dump(Path('data/metadata/E368_TRAIN_exposure.json'),dict(TRAIN_ledger_sha256=sha(reg['TRAIN_ledger']),selected_rows=len(rows),no_new_native_text_or_image=True,reused_exploratory_TRAIN=True,no_protected_content=True,E329_eligibility_unchanged=True,exact_surface_tokens_not_intrinsic_units=True))
assert sum(p.stat().st_size for p in O.rglob('*') if p.is_file())<=reg['new_artifact_cap_bytes']
print(dict(summary=res,predictions=pred,seconds=time.perf_counter()-start))
