import sys,time,traceback,math
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.statistics.unpaired_m import FrozenQ
from src.statistics.markov_collision_moments import length_moments,summarize

def main():
 reg=load('data/metadata/E052_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 prior=prior_checks();out=ROOT/'results/E052/v1';assert not out.exists();out.mkdir(parents=True);start=time.perf_counter();paths=list(reg['input_hashes'])+['src/statistics/markov_collision_moments.py','tests/test_markov_collision_moments.py','tools/run_markov_collision_moments.py'];dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),protocol_sha256=reg['sha256'],hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),main_holdout_used=False))
 try:
  rows=[r for r in readgz('results/E049/v1/occurrences.jsonl.gz') if r['panel']=='EVA_CODEPOINT'];folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');assert all(split[r['folio_group']]['split']=='train' for r in rows);scored=[];done=[];configs={};lengths=[]
  for source in ['ZL','IT']:
   for fold in range(5):
    ev=[r for r in rows if r['source']==source and folds[r['folio_group']]==fold];snap=load(f'results/E046/v1/baseline_{source}_{fold}.json');assert sorted({r['folio_group'] for r in ev})==snap['evaluation_groups'] and not set(snap['fitting_groups'])&set(snap['evaluation_groups']);q=FrozenQ(snap);maximum=max(len(r['token']) for r in ev);mom=length_moments(q,maximum);dump(out/f'moments_{source}_{fold}.json',dict(source=source,fold=fold,fitting_groups=snap['fitting_groups'],evaluation_groups=snap['evaluation_groups'],baseline_sha256=sha(f'results/E046/v1/baseline_{source}_{fold}.json'),**mom));index={m['length']:m for m in mom['moments']};current=[]
    for r in ev:
     w=r['token'];c=sum(a==b for i,a in enumerate(w) for b in w[i+1:]);current.append(dict(id=r['id'],source=source,fold=fold,folio_group=r['folio_group'],locus_id=r['locus_id'],token_index=r['token_index'],token=w,length=len(w),observed_pairs=c,expected_pairs=index[len(w)]['expected_pairs'],length_mass=index[len(w)]['length_mass']))
    for length in sorted({r['length'] for r in current}):
     rr=[r for r in current if r['length']==length];lengths.append(dict(source=source,fold=fold,length=length,tokens=len(rr),observed_pairs=sum(r['observed_pairs'] for r in rr),expected_pairs=index[length]['expected_pairs'],length_mass=index[length]['length_mass']))
    savegz(out/f'scores_{source}_{fold}.jsonl.gz',current);scored+=current;done.append(dict(source=source,fold=fold,maximum_length=maximum,seconds=time.perf_counter()-start));dump(out/'progress.json',dict(status='partial_completed_folds',completed=done));print(source,fold,'complete',round(time.perf_counter()-start,2),flush=True)
    if time.perf_counter()-start>600:raise TimeoutError('Registered runtime cap')
   configs[source]=summarize([r for r in scored if r['source']==source])
  dump(out/'lengths.json',lengths);result=dict(status='complete',created_utc=datetime.now(timezone.utc).isoformat(),configurations=configs,completed=done,score_rows=len(scored),elapsed_seconds=time.perf_counter()-start);dump(out/'results.json',result);print('Complete',result['elapsed_seconds'],'seconds')
 except Exception:dump(out/'failure.json',dict(status='failed_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
