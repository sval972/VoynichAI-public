from pathlib import Path
from datetime import datetime,timezone
from itertools import permutations,product
import sys,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_anchor_constraints import transform,compatible
OUT=Path('results/E125/v1');reg=load('data/metadata/E125_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(p)==h
fixtures=0
for a,b,want in [('abab','xyxy',True),('abac','xyxy',False),('ab','aa',False),('aaaa','bbbb',True),('abc','xyz',True),('abcd','abca',False),('abc','ab',False),('','',True)]:
 assert compatible(a,b)==want;fixtures+=1
for token,level,want in [('poror','L0','poror'),('poror','L1','oror'),('toror','L1','oror'),('orom','L1','orom'),('orom','L2','oror'),('moror','L1','moror'),('mror','L2','mror'),('rrom','L2','rror')]:
 assert transform(token,level)[0]==want;fixtures+=1
def injective_exists(a,b):
 if len(a)!=len(b):return False
 source=sorted(set(a));target=sorted(set(b))
 if len(source)!=len(target):return False
 return any(''.join(dict(zip(source,p))[x] for x in a)==b for p in permutations(target))
# Exhaust all short3-symbol source/target equality cases without shared implementation.
exhaustive=0
for length in range(5):
 for a in map(''.join,product('abc',repeat=length)):
  for b in map(''.join,product('xyz',repeat=length)):
   assert compatible(a,b)==injective_exists(a,b);exhaustive+=1
records=load('results/E123/v1/targets.json');rows=load(OUT/'decisions.json');assert len(rows)==180;seen=set()
for r in rows:
 key=(r['source'],r['target'],r['candidate'],r['level'],r['direction']);assert key not in seen;seen.add(key)
 raw=next(x['full_segment'] for x in records if x['source_id']==r['source'] and x['target']==r['target']);assert raw==r['full_original']
 value=raw
 if r['level']!='L0' and len(raw)==5 and raw[0] in 'pt':value=raw[1:]
 if r['level']=='L2' and value[-1:]=='m':value=value[:-1]+'r'
 observed=value if r['direction']=='forward' else ''.join(reversed(value));assert r['transformed']==value and r['compared_observed']==observed and r['compatible']==injective_exists(observed,r['candidate'])
for r in load(OUT/'permutations.json'):
 # Independent combinations of the two positions occupied by the first character.
 from itertools import combinations
 a,b=list(dict.fromkeys(r['candidate']));values={''.join(a if i in positions else b for i in range(4)) for positions in combinations(range(4),2)}
 assert {p['value'] for p in r['permutations']}==values and len(values)==r['distinct_permutations']==6;assert sum(injective_exists(v,'ABAB') for v in values)==r['alternating']==2;assert r['grouped_sorted']==''.join(sorted(r['candidate'])) and not r['sorted_alternating']
keys=load(OUT/'toy_keys.json');assert keys['source']==reg['toy_source'] and keys['target']==reg['toy_target'];expected={'AB'+''.join(p) for p in permutations('CDEFGH')};assert set(keys['matching_keys'])==expected and len(keys['matching_keys'])==len(expected)==keys['count']==math.factorial(6)==720
summary=load(OUT/'summary.json');assert summary['per_level']=={level:sum(r['compatible'] for r in rows if r['level']==level) for level in reg['levels']}==dict(L0=0,L1=40,L2=60);assert summary['prediction_pass'] and reg['frozen_utc']<summary['created_utc'] and sha('tools/run_anchor_constraints.py')==summary['runner_sha256'];assert not any(summary[k] for k in ['main_holdout_used','sign_merge_accepted','phonetic_mapping','botanical_identity'])
prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),scientific_fixtures=fixtures,exhaustive_equality_cases=exhaustive,independent_decisions=180,permutation_families=5,toy_key_completions=720,prior_unique_hash_checks=len(prior),main_holdout_used=False));print(load(OUT/'validation.json'))

