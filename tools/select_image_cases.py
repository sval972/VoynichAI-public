"""Freeze E033 case list before acquisition. Existing study artifacts read-only."""
import sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,savegz,readgz,prior_checks
from src.statistics.image_case_audit import rank,select

def main():
 out=ROOT/'results/E033/v1'
 if out.exists():raise FileExistsError(out)
 reg=load('data/metadata/E033_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];priors=prior_checks()
 rows=readgz('results/E030/v1/records.jsonl.gz');idx={(r['view'],r['locus_id']):r for r in rows};frame=[]
 for i in range(5):
  for e in readgz(f'results/E032/v1/scores_0_{i}.jsonl.gz'):
   if e['panel']!='ALL_EVA' or not e['affected']:continue
   z=idx['ZL|strict-v1',e['locus_id']];it=idx['IT|strict-v1',e['locus_id']]
   assert z['split']==it['split']=='train'
   frame.append(dict(e,page=z['page'],gain=e['losses']['BASE']-e['losses']['LINE'],witness_agreement=z['tokens']==it['tokens'],source_loci={'ZL':z,'IT':it},ranks={k:rank(v) for k,v in [('disagreement','disagreement|'+e['id']),('pair_event','pair-event|'+e['id']),('pair_base','pair|'+e['base']),('control','control|'+e['line_role']+'_'+e['ending']+'|'+e['id'])]}))
 assert len(frame)==782
 selected=select(frame);byid={e['id']:e for e in frame};canvases=load('data/metadata/yale_canvases.json')['canvases'];cases=[]
 for slot in selected:
  if slot['event_id'] is None:cases.append(dict(slot,event=None,mapping_status='empty_slot'));continue
  e=byid[slot['event_id']];cc=[c for c in canvases if c['label']=={'none':[e['page'][1:]]}]
  cases.append(dict(slot,event=e,mapping_status='exact_single_canvas' if len(cc)==1 else 'unresolved_nonexact_canvas',canvas=cc[0] if len(cc)==1 else None))
 out.mkdir(parents=True);savegz(out/'frame.jsonl.gz',frame)
 inputs=[reg['protocol'],'data/metadata/E033_preregistration.json',reg['prior_seal'],'data/metadata/yale_canvases.json','data/metadata/folio_split.json','data/metadata/E005_development_folds.json','results/E030/v1/records.jsonl.gz','src/statistics/image_case_audit.py','tools/select_image_cases.py','tests/test_image_case_audit.py']+[f'results/E032/v1/scores_0_{i}.jsonl.gz' for i in range(5)]
 payload=dict(created_utc=datetime.now(timezone.utc).isoformat(),status='selected_before_pixels',prior_unique_hash_checks=len(priors),hashes={p:sha(p) for p in inputs},frame_sha256=sha(out/'frame.jsonl.gz'),frame_events=len(frame),cases=cases,main_holdout_used=False)
 dump(out/'selection.json',payload);dump(ROOT/'data/metadata/E033_case_freeze.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),selection='results/E033/v1/selection.json',sha256=sha(out/'selection.json'),new_pixels_viewed=False))
 for c in cases:
  e=c['event'];print(c['slot'],e['locus_id'],e['token_index'],e['token'],e['line_role'],round(e['gain'],4),c['mapping_status'])
if __name__=='__main__':main()
