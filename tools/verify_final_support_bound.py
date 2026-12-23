"""E094 independent direct-word subset extrema and Hebrew-position audit."""
import sys,itertools,subprocess
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from src.corpus.atomic_units import UnitMap
OUT=ROOT/'results/E094/v1'
def control_summary(rr):
 return dict(words=len(rr),words_with_final=sum(bool(r['final_positions']) for r in rr),final_occurrences=sum(len(r['final_positions']) for r in rr),multiple_final_words=sum(len(r['final_positions'])>1 for r in rr),nonterminal_final_words=sum(any(p['index']<len(r['target'])-1 for p in r['final_positions']) for r in rr),per_final={chr(c):sum(p['unit']==chr(c) for r in rr for p in r['final_positions']) for c in [0x5da,0x5dd,0x5df,0x5e3,0x5e5]})
def main():
 assert not (OUT/'validation.json').exists();reg=load('data/metadata/E094_preregistration.json');started=load(OUT/'started.json');repair=load('data/metadata/E094_validation_repair_v2.json');assert reg['frozen_utc']<started['created_utc']<repair['created_utc']
 for p,h in {**reg['inputs'],**started['hashes'],reg['protocol']:reg['sha256'],repair['protocol']:repair['sha256'],'tests/test_final_support_bound.py':repair['original_test_sha256'],'tests/test_final_support_bound_v2.py':repair['corrected_test_sha256'],'results/E094/v1/started.json':repair['production_started_sha256'],'logs/E094_initial_test_failure_reproduced.txt':repair['original_failure_reproduction_sha256']}.items():assert sha(p)==h
 records=readgz('results/E030/v1/records.jsonl.gz');index={(r['view'],r['locus_id']):r for r in records};split=load('data/metadata/folio_split.json');members=load('results/E030/v1/memberships.json');maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/p) for s,p in [('ZL','STA-Eva_def.bit'),('IT','STA-EvaT_def.bit')]}
 for r in records:
  assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'];assert len(r['tokens'])==len(r['units'])==len(r['spans'])
  for word,units,spans in zip(r['tokens'],r['units'],r['spans']):assert maps[r['view'].split('|')[0]].decode(units)==word and maps[r['view'].split('|')[0]].encode(word)==(units,spans)
 results=[];combinations=wordchecks=witnesses_checked=0
 for ci,path in enumerate(sorted((ROOT/'results/E084/v2').glob('configuration_*.json')),1):
  old=load(path);name=old['configuration'];source,policy,cohort,panel=name.split('|');view=source+'|'+policy;rows=[index[view,l] for l in members[source+'|'+policy+'|'+cohort]];tokens=[]
  for r in rows:
   for i,word in enumerate(r['tokens']):tokens.append(dict(token_id=view+'|'+r['locus_id']+'|'+str(i),locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group'],literal=word,units=list(word) if panel=='EVA' else r['units'][i]))
  wc=[Counter(r['units']) for r in tokens];alphabet=sorted({u for c in wc for u in c});eligible=[i for i,u in enumerate(alphabet) if all(c[u]<=1 for c in wc)];frequency=[sum(c[u] for c in wc) for u in alphabet];assert alphabet==old['graph']['alphabet'] and eligible==old['graph']['eligible'] and frequency==old['graph']['frequency'];n=len(alphabet);subsets=[];visited=0;required=max(0,n-22)
  if n<=27:
   for k in range(6):
    for chosen in itertools.combinations(eligible,k):
     visited+=1;counts=[sum(c[alphabet[i]] for i in chosen) for c in wc];wordchecks+=len(wc)
     if all(value<=1 for value in counts):subsets.append(dict(indices=list(chosen),cardinality=k,support=sum(value==1 for value in counts)))
  combinations+=visited;assert subsets==readgz(OUT/f'subsets_{ci:02}.jsonl.gz');mechanisms={};ww=[];den=Counter(r['folio_group'] for r in tokens)
  for mode in ['MISSING_ALLOWED','OBSERVED_FIVE']:
   ss=[r for r in subsets if len(r['indices'])>=required] if mode=='MISSING_ALLOWED' else [r for r in subsets if len(r['indices'])==5];feasible=n<=27 and bool(ss);best=max((r['support'] for r in ss),default=None);sets=[r['indices'] for r in ss if r['support']==best];mechanisms[mode]=dict(feasible=feasible,reason='inventory_capacity' if n>27 else None if feasible else 'no_compatible_subset',feasible_subsets=len(ss),by_cardinality=dict(Counter(str(len(r['indices'])) for r in ss)),minimum_support=min((r['support'] for r in ss),default=None),maximum_support=best,maximum_sets=sets)
   for j,chosen in enumerate(sets):
    units={alphabet[i] for i in chosen};covered=[r for r in tokens if set(r['units'])&units];assert len(covered)==best;support=Counter(r['folio_group'] for r in covered);ww.append(dict(mechanism=mode,maximum_index=j,indices=chosen,units=sorted(units),covered_tokens=covered,physical_groups=[dict(folio_group=g,words=den[g],covered=support[g]) for g in sorted(den)]));witnesses_checked+=len(covered)
  assert ww==readgz(OUT/f'witnesses_{ci:02}.jsonl.gz');denom=dict(loci=len(rows),physical_groups=len(den),tokens=len(tokens),literal_types=len({r['literal'] for r in tokens}),unit_occurrences=sum(len(r['units']) for r in tokens));assert denom==old['denominators'];result=dict(configuration=name,observed_symbols=n,denominators=denom,inventory_feasible=n<=27,required_observed_finals=required,candidate_combinations=visited,mechanisms=mechanisms);assert result==load(OUT/f'configuration_{ci:02}.json');results.append(result)
  print(name,'verified',flush=True)
 controls={};fit=[dict(token_id=r['token_id'],target=r['target'],group=r['book']) for r in readgz('results/E078/v1/fitting_HE_FINAL.jsonl.gz')];intro=[dict(token_id=s['token_id'],target=s['target'],group=p['paragraph_id']) for p in readgz('results/E087/v1/HE/paragraph_spans.jsonl.gz') for s in p['spans'] if s['kind']=='word' and s['eligible']]
 for name,rows in [('HE_BIBLE_FIT',fit),('HE_INTRODUCTION',intro)]:
  audit=[]
  for r in rows:
   positions=[dict(index=i,unit=u) for i,u in enumerate(r['target']) if ord(u) in (1498,1501,1503,1507,1509)];audit.append(dict(**r,final_positions=positions,final_count=len(positions),contains_final=len(positions)>0,multiple_finals=len(positions)>1,nonterminal_final=any(p['index']!=len(r['target'])-1 for p in positions)))
  assert audit==readgz(OUT/f'{name}_audit.jsonl.gz');controls[name]=dict(**control_summary(audit),groups=[dict(group=g,**control_summary([r for r in audit if r['group']==g])) for g in dict.fromkeys(r['group'] for r in audit)])
 result=load(OUT/'summary.json');assert result['configurations']==results and result['controls']==controls and not result['main_holdout_used'];tests=subprocess.run([sys.executable,'-m','unittest','tests.test_final_support_bound_v2'],cwd=ROOT,capture_output=True,text=True,timeout=120);(OUT/'tests_v2.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0;prior=len(prior_checks());dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hashes=prior,tests=9,original_suite_failed=True,validation_repair='experiments/E094_validation_repair_v2.md',configurations=len(results),candidate_combinations=combinations,direct_word_subset_checks=wordchecks,maximum_support_token_witnesses=witnesses_checked,control_words=len(fit)+len(intro),main_holdout_used=False));print('PASS',combinations,wordchecks,witnesses_checked,prior,flush=True)
if __name__=='__main__':main()
