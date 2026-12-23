import sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.statistics.order_exception_bounds import bounds

def main():
 reg=load('data/metadata/E050_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 prior=prior_checks();out=ROOT/'results/E050/v1';assert not out.exists();out.mkdir(parents=True);start=time.perf_counter();paths=list(reg['input_hashes'])+['src/statistics/order_exception_bounds.py','src/statistics/exact_order.py','tests/test_order_exception_bounds.py','tools/run_order_exception_bounds.py'];dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),protocol_sha256=reg['sha256'],hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),main_holdout_used=False))
 try:
  rows=readgz('results/E049/v1/occurrences.jsonl.gz');split=load('data/metadata/folio_split.json');assert all(split[r['folio_group']]['split']=='train' for r in rows);summary={};folios=[]
  for key in load('results/E049/v1/results.json')['configurations']:
   s,p=key.split('|');rr=[r for r in rows if r['source']==s and r['panel']==p];b=bounds(rr);dump(out/(s+'_'+p+'.json'),b);mandatory=set(b['mandatory_ids']);used={i for c in b['certificates'] for i in [c['forward_id'],c['reverse_id']]};retained=set(b['retained_ids'])
   for f in sorted({r['folio_group'] for r in rr}):
    ids={r['id'] for r in rr if r['folio_group']==f};folios.append(dict(source=s,panel=p,folio_group=f,tokens=len(ids),mandatory=len(ids&mandatory),pair_members=len(ids&used),unpaired=len(ids-mandatory-used),upper_retained=len(ids&retained),upper_exempt=len(ids-retained)))
   summary[key]={k:b[k] for k in ['tokens','eligible_tokens','lower_bound','upper_bound','lower_fraction','upper_fraction','gap']};summary[key].update(mandatory=len(mandatory),packed_pairs=len(b['certificates']),unpaired=len(b['unpaired_ids']),accepted_groups=sum(d['accepted'] for d in b['upper_decisions']),rejected_groups=sum(not d['accepted'] for d in b['upper_decisions']))
  dump(out/'folios.json',folios);result=dict(status='complete',created_utc=datetime.now(timezone.utc).isoformat(),configurations=summary,elapsed_seconds=time.perf_counter()-start);dump(out/'results.json',result);print(result)
 except Exception:dump(out/'failure.json',dict(status='failed_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
