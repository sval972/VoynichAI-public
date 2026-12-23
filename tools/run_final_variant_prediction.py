"""Execute preregistered E032 only into a fresh output directory."""
import argparse,platform,sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,savegz,readgz,prior_checks
from src.statistics.final_variant_prediction import COHORTS,PANELS,JointModels,VariantChoices,make_events,score_event,aggregate
from src.statistics.development_models import partition
from src.corpus.atomic_units import UnitMap

RULES={'ZL':'STA-Eva_def.bit','IT':'STA-EvaT_def.bit'}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E032/v1');args=ap.parse_args();out=(ROOT/args.output).resolve()
 if not out.is_relative_to(ROOT):raise ValueError('Project-only output')
 if out.exists():raise FileExistsError('Preserve prior/partial run')
 reg=load('data/metadata/E032_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256']
 checks=prior_checks();out.mkdir(parents=True);start=time.perf_counter()
 files=['experiments/E032_prediction_protocol_v1.md','data/metadata/E032_preregistration.json','results/E031/report_artifact_manifest.json','results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','data/metadata/folio_split.json','data/metadata/E005_development_folds.json','src/corpus/atomic_units.py','src/statistics/final_variant_support.py','src/statistics/development_models.py','src/statistics/joint_models.py','src/statistics/final_variant_prediction.py','tools/run_final_variant_prediction.py','tools/run_positional_inventory.py','tests/test_final_variant_prediction.py']+[f'data/raw/E008_sources/{f}' for f in RULES.values()]
 prov=dict(created_utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),command='python tools/run_final_variant_prediction.py --output '+args.output,hashes={p:sha(p) for p in files},prior_unique_hash_checks=len(checks),main_holdout_used=False)
 dump(out/'started.json',prov)
 try:
  records=readgz('results/E030/v1/records.jsonl.gz');members=load('results/E030/v1/memberships.json');folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json')
  for r in records:assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
  maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/f) for s,f in RULES.items()};configs={};allrows=[]
  for ci,cohort in enumerate(COHORTS):
   view='|'.join(cohort.split('|')[:2]);loci=set(members[cohort]);rr=[r for r in records if r['view']==view and r['locus_id'] in loci]
   assert {r['locus_id'] for r in rr}==loci and len(rr)==len(loci)
   events=make_events(rr,maps[cohort.split('|')[0]],folds)
   for fold in range(5):
    fit,ev=partition(rr,folds,fold);fe=[e for e in events if e['fold']!=fold];ee=[e for e in events if e['fold']==fold]
    model=JointModels([t for r in fit for t in r['tokens']]);choices={p:VariantChoices(fe,p) for p in PANELS}
    snap=dict(cohort=cohort,fold=fold,fit_groups=sorted({r['folio_group'] for r in fit}),evaluation_groups=sorted({r['folio_group'] for r in ev}),fit_loci=sorted(r['locus_id'] for r in fit),evaluation_loci=sorted(r['locus_id'] for r in ev),baseline=model.snapshot(),baseline_complexity=model.complexity('M2P'),choices={p:v.snapshot() for p,v in choices.items()})
    savegz(out/f'fit_{ci}_{fold}.jsonl.gz',[snap])
    scored=[dict(configuration=cohort+'|'+p,**score_event(model,choices[p],e)) for p in PANELS for e in ee]
    savegz(out/f'scores_{ci}_{fold}.jsonl.gz',scored);allrows.extend(scored)
    print(f'cohort {ci+1}/4 fold {fold+1}/5 saved',flush=True)
   for panel in PANELS:
    config=cohort+'|'+panel;configs[config]=aggregate([r for r in allrows if r['configuration']==config])
  gates={}
  for s in RULES:
   st=configs[s+'|strict-v1|witness_matched|ALL_EVA'];g=st['gain_vs_line']
   gates[s]=dict(line_beats_base=g['BASE']>0,line_beats_m2p=g['M2P']>0,four_positive_folds=st['positive_line_vs_base_folds']>=4,line_beats_marker=g['MARKER']>0)
  result=dict(status='complete',provenance=prov,configurations=configs,decision=dict(primary_gates=gates,bounded_development_signal=all(v for z in gates.values() for v in z.values())),score_rows=len(allrows),elapsed_seconds=time.perf_counter()-start,artifacts={p.name:sha(p) for p in sorted(out.iterdir()) if p.is_file()})
  dump(out/'results.json',result);print(result['decision']);print('seconds',result['elapsed_seconds'],'bytes',sum(p.stat().st_size for p in out.iterdir()))
 except Exception:
  dump(out/'failure.json',dict(status='failed_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
