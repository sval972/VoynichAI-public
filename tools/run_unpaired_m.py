"""E047 fixed partner-free control, reusing frozen E046 baseline counts."""
import sys,time,traceback,math
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.statistics.unpaired_m import FrozenQ,solve_mass,CategoryChoices,rescore,summarize

def main():
 out=ROOT/'results/E047/v1';assert not out.exists();reg=load('data/metadata/E047_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256'];prior=prior_checks();out.mkdir(parents=True);start=time.perf_counter();paths=[reg['protocol'],'data/metadata/E047_preregistration.json',reg['prior_seal'],'results/E046/v1/frame.jsonl.gz','results/E046/v1/results.json','data/metadata/folio_split.json','data/metadata/E005_development_folds.json','src/statistics/unpaired_m.py','src/statistics/word_termination.py','tests/test_unpaired_m.py','tools/run_unpaired_m.py']+[f'results/E046/v1/{kind}_{s}_{i}.{ext}' for s in ['ZL','IT'] for i in range(5) for kind,ext in [('baseline','json'),('scores','jsonl.gz')]]
 # E046 score filenames include the unchanged ALL_EVA panel.
 paths=[p.replace('/scores_ZL_','/scores_ZL_ALL_EVA_').replace('/scores_IT_','/scores_IT_ALL_EVA_') for p in paths];prov=dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},numpy_version=np.__version__,prior_unique_hash_checks=len(prior),main_holdout_used=False);dump(out/'started.json',prov)
 try:
  split=load('data/metadata/folio_split.json');foldmap=load('data/metadata/E005_development_folds.json')['folds'];frame=[r for r in readgz('results/E046/v1/frame.jsonl.gz') if r['panel']=='ALL_EVA'];assert all(r['split']==split[r['folio_group']]['split']=='train' and r['fold']==foldmap[r['folio_group']] for r in frame);complete=[];scores={s:[] for s in ['ZL','IT']}
  for source in ['ZL','IT']:
   for fold in range(5):
    baseline=f'results/E046/v1/baseline_{source}_{fold}.json';q=FrozenQ(load(baseline));normalizer=solve_mass(q);normalizer.update(source=source,fold=fold,baseline=baseline,baseline_sha256=sha(baseline));dump(out/f'normalizer_{source}_{fold}.json',normalizer);fit=[r for r in frame if r['source']==source and r['fold']!=fold];ev=[r for r in frame if r['source']==source and r['fold']==fold];assert not {r['folio_group'] for r in fit}&{r['folio_group'] for r in ev};choices=CategoryChoices(fit);dump(out/f'choices_{source}_{fold}.json',dict(source=source,fold=fold,fitting_groups=sorted({r['folio_group'] for r in fit}),evaluation_groups=sorted({r['folio_group'] for r in ev}),counts=choices.snapshot()));old=readgz(f'results/E046/v1/scores_{source}_ALL_EVA_{fold}.jsonl.gz');assert [r['id'] for r in old]==[r['id'] for r in ev];new=[]
    for row in old:
     bits,probs=q.score(row['token']);assert math.isclose(bits,row['losses']['Q'],rel_tol=1e-12,abs_tol=1e-12);assert len(probs)==len(row['baseline_probabilities_including_eos']) and all(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12) for a,b in zip(probs,row['baseline_probabilities_including_eos']));new.append(rescore(row,normalizer['category_mass'],choices))
    savegz(out/f'scores_{source}_{fold}.jsonl.gz',new);scores[source]+=new;complete.append(dict(source=source,fold=fold,seconds=time.perf_counter()-start));dump(out/'progress.json',dict(completed=complete));print(source,fold,'complete',round(time.perf_counter()-start,2),flush=True)
    if time.perf_counter()-start>300:raise TimeoutError('Registered five-minute cap; completed folds preserved')
  configs={s:summarize(rr) for s,rr in scores.items()};layout={};pairbenefit={};generic={}
  for s,c in configs.items():
   x=c['contrasts'];layout[s]=dict(Q_gain_positive=x['Q->M_LINE']['mean_folio_gain']>0,GLOBAL_gain_positive=x['M_GLOBAL->M_LINE']['mean_folio_gain']>0,GLOBAL_four_folds=x['M_GLOBAL->M_LINE']['positive_folds']>=4)
  for rel in ['RM','LM','IIN_M']:
   pairbenefit[rel]={s:dict(mean_gain_positive=c['contrasts'][rel+'_LINE->M_LINE']['mean_folio_gain']<0,four_folds=len(c['contrasts'][rel+'_LINE->M_LINE']['negative_folds'])>=4) for s,c in configs.items()};generic[rel]={s:dict(mean_gain_positive=c['contrasts'][rel+'_LINE->M_LINE']['mean_folio_gain']>0,four_folds=c['contrasts'][rel+'_LINE->M_LINE']['positive_folds']>=4) for s,c in configs.items()}
  decisions=dict(layout_source_gates=layout,general_layout_success=all(all(v.values()) for v in layout.values()),pair_source_gates=pairbenefit,pair_specific_success={rel:all(all(v.values()) for v in ss.values()) for rel,ss in pairbenefit.items()},generic_source_gates=generic,generic_dominance=all(all(all(v.values()) for v in ss.values()) for ss in generic.values()));size=sum(p.stat().st_size for p in out.iterdir());assert size<40000000;dump(out/'results.json',dict(status='complete_pending_independent_forward_bounds',created_utc=datetime.now(timezone.utc).isoformat(),provenance=prov,completed=complete,configurations=configs,decisions=decisions,bytes_before_results=size,elapsed_seconds=time.perf_counter()-start));print(decisions,flush=True)
 except Exception:dump(out/'failure.json',dict(status='failed_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
