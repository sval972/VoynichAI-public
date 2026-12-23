"""E075 enumeration is frozen before post-result diagnostic evaluation."""
import sys,json,gzip,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz
from src.statistics.final_set import *
VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];out=ROOT/'results/E075/v1'
def enumerate_phase():
 assert not out.exists();reg=load('data/metadata/E075_preregistration.json')
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 out.mkdir(parents=True);t=time.perf_counter();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),runner_sha256=sha('tools/run_final_set.py'),module_sha256=sha('src/statistics/final_set.py')));rows=[]
 for view in VIEWS:
  req=load(f'results/E071/v1/request_{view}.json');g=graph(req['cipher_bags'],len(req['alphabet']));sets=enumerate_sets(g,5);rows.append(dict(view=view,graph=g,sets=sets));print(dict(view=view,eligible=len(g['eligible']),sets=len(sets)),flush=True)
 dump(out/'candidate_sets.json',rows);dump(out/'enumeration_frozen.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),candidate_sha256=sha(out/'candidate_sets.json'),seconds=time.perf_counter()-t))
def evaluate_phase():
 assert not (out/'evaluation_started.json').exists();frozen=load(out/'enumeration_frozen.json');assert frozen['candidate_sha256']==sha(out/'candidate_sets.json');dump(out/'evaluation_started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),frozen_sha256=sha(out/'enumeration_frozen.json')));candidate=load(out/'candidate_sets.json');assessments=[];summary=[];he_stages=None
 for entry in candidate:
  v=entry['view'];stages=dict(estimation=readgz(f'results/E071/v1/estimation_{v}.jsonl.gz'),evaluation1=readgz(f'results/E071/v1/evaluation_{v}.jsonl.gz'),evaluation2=readgz(f'results/E072/v1/evaluation_{v}.jsonl.gz'));bags={s:cipher_bags(rr) for s,rr in stages.items()};rows=[]
  for subset in entry['sets']:rows.append(dict(view=v,subset=subset,stages={s:violations(b,subset) for s,b in bags.items()}))
  assessments+=rows;summary.append(dict(view=v,eligible=len(entry['graph']['eligible']),feasible_sets=len(rows),survives_evaluation1=sum(r['stages']['evaluation1']['violating_occurrences']==0 for r in rows),survives_evaluation2=sum(r['stages']['evaluation2']['violating_occurrences']==0 for r in rows),survives_both=sum(all(r['stages'][s]['violating_occurrences']==0 for s in ['evaluation1','evaluation2']) for r in rows)))
  if v=='HE_FINAL':he_stages=stages;he_bags=bags;he_candidates=entry['sets']
 finals=set(chr(i) for i in [0x05da,0x05dd,0x05df,0x05e3,0x05e5]);truth=next(r for r in load('results/E071/v1/evaluation_keys.json') if r['view']=='HE_FINAL');a=truth['alphabet'];key=truth['cipher_to_plain_indices'];true_set=sorted(i for i,j in enumerate(key) if a[j] in finals);assert len(true_set)==5;keysets=[dict(source='truth',start=None,selected=False,subset=true_set)];exceptions=[];position_summary=[]
 for stage,rows in he_stages.items():
  occurrences=words=count_bad=position_bad=0
  for r in rows:
   positions=[i for i,c in enumerate(r['target']) if c in finals];occurrences+=len(positions);words+=bool(positions);cb=len(positions)>1;pb=any(i!=len(r['target'])-1 for i in positions);count_bad+=cb;position_bad+=pb
   if cb or pb:exceptions.append(dict(stage=stage,token_id=r['token_id'],target=r['target'],positions=positions,count_violation=cb,position_violation=pb))
  position_summary.append(dict(stage=stage,n=len(rows),words_with_final=words,final_occurrences=occurrences,count_violations=count_bad,nonterminal_words=position_bad))
 for e in ['E071','E072']:
  selected=next(r for r in load(f'results/{e}/v1/selected_keys.json')['rows'] if r['view']=='HE_FINAL')['start']
  for start in range(4):
   r=json.loads(gzip.decompress((ROOT/f'results/{e}/v1/search_HE_FINAL_{start}.json.gz').read_bytes()));subset=sorted(i for i,j in enumerate(r['final_key']) if a[j] in finals);keysets.append(dict(source=e,start=start,selected=start==selected,subset=subset))
 for r in keysets:r.update(exact_final_set=r['subset']==true_set,estimation_feasible=r['subset'] in he_candidates,stages={s:violations(b,r['subset']) for s,b in he_bags.items()})
 dump(out/'candidate_evaluation.json',assessments);dump(out/'hebrew_key_sets.json',keysets);dump(out/'source_position_audit.json',dict(summary=position_summary,exceptions=exceptions));dump(out/'summary.json',dict(views=summary,true_final_set=true_set,hebrew_true_set_feasible=true_set in he_candidates,source_exceptions=len(exceptions)));print(load(out/'summary.json'),flush=True)
if __name__=='__main__':
 assert len(sys.argv)==2;dict(enumerate=enumerate_phase,evaluate=evaluate_phase)[sys.argv[1]]()
