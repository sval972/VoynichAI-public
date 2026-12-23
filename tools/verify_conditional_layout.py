"""Independent E037 source tables, slot-assignment enumeration DP, rational reference."""
import sys,time,math,traceback
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction
from functools import lru_cache
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from tools.verify_unit_audit import independent_encode
COHORTS=('ZL|strict-v1|witness_matched','IT|strict-v1|witness_matched','ZL|uncertain-split-v1|spacing_matched','ZL|uncertain-join-v1|spacing_matched');CELLS=('interior_r','interior_m','last_r','last_m');CHECKS=0
@lru_cache(None)
def slot_distribution(c):
 n=sum(c);l=c[2]+c[3];m=c[1]+c[3];dp={(0,0):1}
 for i in range(n):
  nxt=defaultdict(int)
  for (used,last),ways in dp.items():
   if used+n-i-1>=m:nxt[used,last]+=ways
   if used<m:nxt[used+1,last+int(i<l)]+=ways
  dp=nxt
 weights={x:w for (used,x),w in dp.items() if used==m};den=sum(weights.values());return {x:Fraction(w,den) for x,w in weights.items()}
def getrat(r):
 x=Fraction(int(r['numerator']),int(r['denominator']));assert str(x.numerator)==r['numerator'] and str(x.denominator)==r['denominator'];assert float(x)==r['decimal'];return x
def check_reference(tables,saved):
 global CHECKS
 p={0:Fraction(1)};obs=sum(c['last_m'] for c in tables);expected=Fraction(0)
 for c in tables:
  q=slot_distribution(tuple(c[k] for k in CELLS));nxt=defaultdict(Fraction)
  for x,a in p.items():
   for y,b in q.items():nxt[x+y]+=a*b
  p=dict(nxt);expected+=sum(x*a for x,a in q.items())
 assert saved['strata']==len(tables) and saved['occurrences']==sum(sum(c.values()) for c in tables);assert saved['observed_last_m']==obs;assert getrat(saved['expected_last_m'])==expected;assert getrat(saved['excess'])==obs-expected;assert getrat(saved['upper_tail'])==sum(v for x,v in p.items() if x>=obs)
 ds=saved['distribution'];actual={ds['offset']+i:Fraction(int(w),int(ds['denominator'])) for i,w in enumerate(ds['weights'])};assert actual==p;assert sum(p.values())==1;CHECKS+=1

def verify():
 start=time.perf_counter();prior=prior_checks();out=ROOT/'results/E037/v1';d=load(out/'results.json');reg=load('data/metadata/E037_preregistration.json');assert d['status']=='complete';assert reg['frozen_utc']<d['provenance']['created_utc'];assert not reg['conditional_outcomes_computed'] and reg['source_contingency_tables_previously_inspected'];assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256']
 for p,h in d['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in d['artifacts'].items():assert sha(out/p)==h,p
 raw=readgz('results/E030/v1/records.jsonl.gz');members=load('results/E030/v1/memberships.json');splits=load('data/metadata/folio_split.json');maps=load('results/E008/v1/mapping_inventory.json');old=load('results/E031/v1/results.json');oldstrata=readgz('results/E031/v1/strata.jsonl.gz');compat={};count=0
 for cohort in COHORTS:
  source,policy,_=cohort.split('|');loci=set(members[cohort]);rr=[r for r in raw if r['view']==source+'|'+policy and r['locus_id'] in loci];assert len(rr)==len(loci);events=[];rules=maps[source]['scoped_rules'];inverse={r['code']:r['spelling'] for r in rules}
  for r in rr:
   assert r['split']=='train' and splits[r['folio_group']]['split']=='train'
   for i,w in enumerate(r['tokens']):
    if len(w)<2 or i==0 or w[-1] not in 'rm':continue
    base=w[:-1];key=source,base
    if key not in compat:
     ss=[independent_encode(base+c,rules) for c in 'rm'];cc=[[x['code'] for x in spans] for spans in ss];compat[key]=cc[0][:-1]==cc[1][:-1] and all(spans[-1]['start']==len(base) and inverse[spans[-1]['code']]==c for spans,c in zip(ss,'rm'))
    events.append(dict(base=base,folio=r['folio_group'],paragraph='marked_end' if r['paragraph_end'] else 'unmarked_unknown',cell=('last' if i==len(r['tokens'])-1 else 'interior')+'_'+w[-1],compatible=compat[key]))
  for panel in ['ALL_EVA','STA_STANDALONE']:
   for scope in ['BASE_FOLIO','BASE_FOLIO_PARAGRAPH']:
    config=cohort+'|'+panel+'|'+scope;z=d['configurations'][config];grouped={}
    for e in events:
     if panel=='STA_STANDALONE' and not e['compatible']:continue
     key=(e['base'],e['folio'])+((e['paragraph'],) if scope.endswith('PARAGRAPH') else ())
     if key not in grouped:grouped[key]={k:0 for k in CELLS}
     grouped[key][e['cell']]+=1
    original={tuple(s['context']):s['counts'] for s in oldstrata if s['configuration']==config};assert grouped==original;count+=len(grouped);assert z['ready_E031']==old['configurations'][config]['ready'];assert len(z['stratum_references'])==len(grouped)
    var={k:c for k,c in grouped.items() if len(slot_distribution(tuple(c[x] for x in CELLS)))>1};fc=Counter();bc=Counter()
    for k,c in var.items():fc[k[1]]+=sum(c.values());bc[k[0]]+=sum(c.values())
    assert z['variable_strata']==len(var);assert z['variable_occurrences']==sum(fc.values());assert z['variable_folios']==len(fc);assert z['variable_bases']==len(bc);assert z['folio_occurrences']==dict(fc);assert z['base_occurrences']==dict(bc);assert z['maximum_folio_fraction']==(max(fc.values())/sum(fc.values()) if fc else None)
    assert [tuple(s['context']) for s in z['stratum_references']]==sorted(grouped)
    for row in z['stratum_references']:
     key=tuple(row['context']);assert row['counts']==grouped[key] and row['variable']==(key in var);check_reference([grouped[key]],row['reference'])
    check_reference(list(grouped.values()),z['reference']);folios=set(k[1] for k in grouped);assert set(z['by_folio'])==folios==set(z['leave_one_folio_out'])
    for g in folios:
     check_reference([c for k,c in grouped.items() if k[1]==g],z['by_folio'][g]);check_reference([c for k,c in grouped.items() if k[1]!=g],z['leave_one_folio_out'][g])
  print('independently verified',cohort,flush=True)
 gates={}
 for source in ['ZL','IT']:
  z=d['configurations'][source+'|strict-v1|witness_matched|ALL_EVA|BASE_FOLIO'];gates[source]=dict(positive_excess=getrat(z['reference']['excess'])>0,all_single_folio_omissions_positive=all(getrat(v['excess'])>0 for v in z['leave_one_folio_out'].values()))
 assert d['decision']==dict(gates=gates,direction_criterion=all(v for g in gates.values() for v in g.values()))
 return dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),configurations=16,source_tables=count,exact_reference_checks=CHECKS,unique_slot_distributions=slot_distribution.cache_info().currsize,prior_unique_hash_checks=len(prior),main_holdout_used=False,seconds=time.perf_counter()-start,verifier_sha256=sha('tools/verify_conditional_layout.py'))
if __name__=='__main__':
 try:
  result=verify();p=ROOT/'results/E037/v1/validation.json'
  if not p.exists():dump(p,result)
  print(result)
 except Exception:
  dump(ROOT/'logs'/('E037_verification_failure_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'.json'),dict(traceback=traceback.format_exc()));raise
