"""E051 independent slot-pair arithmetic and exact aggregate reconstruction."""
import sys,itertools,io,unittest
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
prior=prior_checks();reg=load('data/metadata/E051_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
start=load('results/E051/v1/started.json');assert start['created_utc']>reg['frozen_utc']
for p,h in start['hashes'].items():assert sha(p)==h
native={r['id']:r for r in readgz('results/E049/v1/occurrences.jsonl.gz')};rows=readgz('results/E051/v1/occurrences.jsonl.gz');strata=readgz('results/E051/v1/strata.jsonl.gz');folios=load('results/E051/v1/folios.json');lengths=load('results/E051/v1/lengths.json');result=load('results/E051/v1/results.json');by={r['id']:r for r in rows};assert set(by)==set(native) and len(rows)==len(native)==result['occurrence_rows'];groups=defaultdict(list);pair_comparisons=0
for r in rows:
 raw=native[r['id']]
 for k in ['source','panel','folio_group','locus_id','token_index','token','units']:assert r[k]==raw[k]
 word=r['units'];part=sorted([len(list(g)) for _,g in itertools.groupby(sorted(word))],reverse=True);c=sum(a==b for a,b in itertools.combinations(word,2));pair_comparisons+=len(word)*(len(word)-1)//2;assert r['partition']==part and r['collision_pairs']==c and r['repeated']==any(x>1 for x in part);groups[r['source'],r['panel'],r['folio_group'],len(word)].append(r)
assert len(strata)==len(groups)==result['stratum_rows'];checked={}
for s in strata:
 key=s['source'],s['panel'],s['folio_group'],s['length'];rr=groups[key];assert s['ids']==[r['id'] for r in rr];words=[r['units'] for r in rr];n=len(words);length=len(words[0]);slots=[u for w in words for u in w];counts=Counter(slots);columns=[Counter(w[j] for w in words) for j in range(length)];m=len(slots)
 # Sum conditional matches after picking each possible first slot, without replacement.
 match_numerator=sum(counts[u]-1 for u in slots);ep=Fraction(n*length*(length-1)*match_numerator,2*m*(m-1)) if m>1 else Fraction(0)
 # Dot products of position marginals; each of n receiving words has independent column draws.
 ec=sum((Fraction(sum(columns[j][a]*columns[k][a] for a in set(columns[j])&set(columns[k])),n) for j,k in itertools.combinations(range(length),2)),Fraction(0))
 expected=dict(tokens=n,length=length,pool=dict(sorted(counts.items())),columns=[dict(sorted(c.items())) for c in columns],observed_pairs=sum(r['collision_pairs'] for r in rr),pool_expected=str(ep),column_expected=str(ec),partition_counts=dict(sorted(Counter(','.join(map(str,r['partition'])) for r in rr).items())),repeated_tokens=sum(r['repeated'] for r in rr),variable_columns=sum(len(c)>1 for c in columns));assert all(s[k]==v for k,v in expected.items());checked[key]=expected
expected_folios=[];expected_lengths=[]
for key,v in result['configurations'].items():
 source,panel=key.split('|');ss=[s for s in strata if (s['source'],s['panel'])==(source,panel)];rr=[r for r in rows if (r['source'],r['panel'])==(source,panel)];fs=[]
 for g in sorted({r['folio_group'] for r in rr}):
  ff=[r for r in rr if r['folio_group']==g];sg=[s for s in ss if s['folio_group']==g];n=len(ff);obs=sum(r['collision_pairs'] for r in ff);ep=sum((Fraction(s['pool_expected']) for s in sg),Fraction(0));ec=sum((Fraction(s['column_expected']) for s in sg),Fraction(0));f=dict(source=source,panel=panel,folio_group=g,tokens=n,observed_pairs=obs,pool_expected=str(ep),column_expected=str(ec),observed_per_token=str(Fraction(obs,n)),pool_per_token=str(ep/n),column_per_token=str(ec/n),residual_pool=str((obs-ep)/n),residual_column=str((obs-ec)/n));fs.append(f);expected_folios.append(f)
 metrics=['observed_per_token','pool_per_token','column_per_token','residual_pool','residual_column'];primary={k:str(sum((Fraction(f[k]) for f in fs),Fraction(0))/len(fs)) for k in metrics};primary['column_minus_pool']=str(Fraction(primary['column_per_token'])-Fraction(primary['pool_per_token']));assert v['primary']==primary and v['tokens']==len(rr) and v['physical_groups']==len(fs)
 pooled=dict(observed_pairs=sum(f['observed_pairs'] for f in fs),pool_expected=str(sum((Fraction(f['pool_expected']) for f in fs),Fraction(0))),column_expected=str(sum((Fraction(f['column_expected']) for f in fs),Fraction(0))));pooled.update(observed_per_token=str(Fraction(pooled['observed_pairs'],len(rr))),pool_per_token=str(Fraction(pooled['pool_expected'])/len(rr)),column_per_token=str(Fraction(pooled['column_expected'])/len(rr)));assert v['pooled']==pooled
 for model in ['pool','column']:
  vals=[Fraction(f['residual_'+model]) for f in fs];loo=[sum(vals[:i]+vals[i+1:])/(len(vals)-1) for i in range(len(vals))];expected=dict(positive_folios=sum(x>0 for x in vals),negative_folios=sum(x<0 for x in vals),zero_folios=sum(x==0 for x in vals),leave_one_out_min=str(min(loo)),leave_one_out_max=str(max(loo)));assert v['diagnostics'][model]==expected
 support=dict(strata=len(ss),singleton_strata=sum(s['tokens']==1 for s in ss),singleton_tokens=sum(s['tokens'] for s in ss if s['tokens']==1),multiple_token_strata=sum(s['tokens']>=2 for s in ss),multiple_stratum_tokens=sum(s['tokens'] for s in ss if s['tokens']>=2),variable_columns=sum(s['variable_columns'] for s in ss),movable_stratum_tokens=sum(s['tokens'] for s in ss if s['variable_columns']>=1),movable_stratum_positions=sum(s['tokens']*s['length'] for s in ss if s['variable_columns']>=1),two_variable_column_tokens=sum(s['tokens'] for s in ss if s['length']>=2 and s['variable_columns']>=2));assert v['support']==support
 for length in sorted({len(r['units']) for r in rr}):
  ll=[r for r in rr if len(r['units'])==length];expected_lengths.append(dict(source=source,panel=panel,length=length,tokens=len(ll),partition_counts=dict(sorted(Counter(','.join(map(str,r['partition'])) for r in ll).items())),repeated_tokens=sum(r['repeated'] for r in ll),collision_pairs=sum(r['collision_pairs'] for r in ll)))
assert folios==expected_folios and lengths==expected_lengths and len(lengths)==result['length_rows']
stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_multiplicity');test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(ROOT/'results/E051/v1/test_output.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful()
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),occurrence_rows=len(rows),explicit_unit_pair_comparisons=pair_comparisons,strata=len(strata),folio_rows=len(folios),length_rows=len(lengths),tests=test.testsRun,verifier_sha256=sha('tools/verify_multiplicity.py'),arithmetic='Exact rational conditional expectations and aggregates',main_holdout_used=False);dump(ROOT/'results/E051/v1/validation.json',v);print(v)
