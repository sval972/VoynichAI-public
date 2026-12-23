"""E052 independent flat-state factorial-moment and score verification."""
import sys,math,io,unittest
from pathlib import Path
from fractions import Fraction
from datetime import datetime,timezone
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
checks=0
def close(a,b):
 global checks
 checks+=1;assert math.isclose(float(a),float(b),rel_tol=1e-11,abs_tol=1e-10),(a,b)
def array_close(a,b):
 global checks
 a=np.asarray(a);b=np.asarray(b);assert a.shape==b.shape and np.allclose(a,b,rtol=1e-11,atol=1e-10);checks+=a.size
prior=prior_checks();reg=load('data/metadata/E052_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
start=load('results/E052/v1/started.json');assert start['created_utc']>reg['frozen_utc']
for p,h in start['hashes'].items():assert sha(p)==h
result=load('results/E052/v1/results.json');native=[r for r in readgz('results/E049/v1/occurrences.jsonl.gz') if r['panel']=='EVA_CODEPOINT'];folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');allrows=[];lengthrows=[];certificates=[];probvectors=0
for source in ['ZL','IT']:
 for fold in range(5):
  base=load(f'results/E046/v1/baseline_{source}_{fold}.json');s=base['baseline'];saved=load(f'results/E052/v1/moments_{source}_{fold}.json');a=s['alphabet'];n=len(a);symbols=a+['$'];uni=s['unigram'];one_counts={x['context']:x['counts'] for x in s['m1']};two_counts={x['context']:x['counts'] for x in s['m2']}
  def dist(ctx):
   one=one_counts.get(ctx[-1],{});two=two_counts.get(ctx,{});out=[]
   for c in symbols:
    p=(uni.get(c,0)+s['alpha'])/(sum(uni.values())+len(symbols)*s['alpha']);p=(one.get(c,0)+s['strength']*p)/(sum(one.values())+s['strength']);p=(two.get(c,0)+s['strength']*p)/(sum(two.values())+s['strength']);out.append(p)
   if ctx=='^^':den=math.fsum(out[:-1]);out=[p/den for p in out[:-1]]+[0.]
   assert abs(math.fsum(out)-1)<=1e-12 and all(p>=0 for p in out);return out
  first=np.array(dist('^^'));one=np.array([dist('^'+c) for c in a]);two=np.array([dist(b+c) for b in a for c in a]);array_close(first,saved['first']);array_close(one,saved['one']);array_close(two.reshape(n,n,n+1),saved['two']);assert first[-1]==0 and min(one[:,-1])>0 and min(two[:,-1])>0
  ev=[r for r in native if r['source']==source and folds[r['folio_group']]==fold];assert sorted({r['folio_group'] for r in ev})==saved['evaluation_groups']==base['evaluation_groups'] and saved['fitting_groups']==base['fitting_groups'];assert not set(base['fitting_groups'])&set(base['evaluation_groups']);assert saved['baseline_sha256']==sha(f'results/E046/v1/baseline_{source}_{fold}.json')
  assert all(split[r['folio_group']]['split']=='train' for r in ev);maximum=max(len(r['token']) for r in ev);assert len(saved['moments'])==maximum;dest=(np.tile(np.arange(n),n)[:,None]*n+np.arange(n)[None,:]).ravel();p=two[:,:-1];eos=two[:,-1];weights={1:first[:-1]};mass={1:float(first[:-1]@one[:,-1])};gm={i:0. for i in range(1,maximum+1)};countm={i:0. for i in range(1,maximum+1)}
  if maximum>=2:weights[2]=(first[:-1,None]*one[:,:-1]).ravel()
  for length in range(2,maximum+1):
   mass[length]=float(weights[length]@eos)
   if length<maximum:weights[length+1]=np.bincount(dest,weights=(weights[length][:,None]*p).ravel(),minlength=n*n)
  for target in range(n):
   hit=np.arange(n)==target;countm[1]+=float((first[:-1]*hit)@one[:,-1]);label_count=(hit[:,None].astype(int)+hit[None,:].astype(int)).ravel()
   if maximum>=2:f=weights[2]*label_count;h=weights[2]*label_count*(label_count-1)
   for length in range(2,maximum+1):
    gm[length]+=float(h@eos)/2;countm[length]+=float(f@eos)
    if length<maximum:
     hn=np.bincount(dest,weights=((h[:,None]+2*f[:,None]*hit[None,:])*p).ravel(),minlength=n*n);fn=np.bincount(dest,weights=((f[:,None]+weights[length][:,None]*hit[None,:])*p).ravel(),minlength=n*n);h,f=hn,fn
  cumulative=0.;expected={}
  for m in saved['moments']:
   length=m['length'];z=mass[length];g=gm[length];w=float(weights[length].sum());cumulative+=z;wanted=dict(length=length,prefix_mass=w,length_mass=z,collision_mass=g,expected_pairs=g/z,cumulative_length_mass=cumulative,continuation_mass=w-z,mass_total=cumulative+w-z)
   for k,v in wanted.items():close(m[k],v)
   close(countm[length]/z,length);close(wanted['mass_total'],1);expected[length]=g/z
  old=readgz(f'results/E046/v1/scores_{source}_ALL_EVA_{fold}.jsonl.gz');oldmap={(r['locus_id'],r['token_index']):r for r in old}
  actual=readgz(f'results/E052/v1/scores_{source}_{fold}.jsonl.gz');assert len(actual)==len(ev)
  for raw,new in zip(ev,actual):
   w=raw['token'];c=sum(w[i]==w[j] for i in range(len(w)) for j in range(i+1,len(w)));wanted=dict(id=raw['id'],source=source,fold=fold,folio_group=raw['folio_group'],locus_id=raw['locus_id'],token_index=raw['token_index'],token=w,length=len(w),observed_pairs=c,expected_pairs=expected[len(w)],length_mass=mass[len(w)])
   for k,v in wanted.items():
    if isinstance(v,float):close(new[k],v)
    else:assert new[k]==v
   previous=oldmap[raw['locus_id'],raw['token_index']];assert previous['token']==w;probs=[dist(('^^'+w[:i])[-2:])[symbols.index(c)] for i,c in enumerate(w+'$')];array_close(probs,previous['baseline_probabilities_including_eos']);probvectors+=1;allrows.append(wanted)
  for length in sorted({len(r['token']) for r in ev}):
   rr=[r for r in actual if r['length']==length];lengthrows.append(dict(source=source,fold=fold,length=length,tokens=len(rr),observed_pairs=sum(r['observed_pairs'] for r in rr),expected_pairs=expected[length],length_mass=mass[length]))
  certificates.append(dict(source=source,fold=fold,lengths=maximum,maximum_moment_difference=max(abs(m['collision_mass']-gm[m['length']]) for m in saved['moments']),method='Sum of independent scalar factorial count moments via flat-state bincount'))
oldlengths=load('results/E052/v1/lengths.json');assert len(oldlengths)==len(lengthrows)
for a,b in zip(oldlengths,lengthrows):
 for k,v in b.items():
  if isinstance(v,float):close(a[k],v)
  else:assert a[k]==v
for source,c in result['configurations'].items():
 rr=[r for r in allrows if r['source']==source];fs=[]
 for group in sorted({r['folio_group'] for r in rr}):
  rows=[r for r in rr if r['folio_group']==group];n=len(rows);obs=sum(r['observed_pairs'] for r in rows);ex=math.fsum(r['expected_pairs'] for r in rows);fs.append(dict(folio_group=group,fold=rows[0]['fold'],tokens=n,observed_pairs=obs,expected_pairs=ex,observed_per_token=obs/n,expected_per_token=ex/n,residual=(obs-ex)/n))
 for actual,want in zip(c['folios'],fs):
  for k,v in want.items():
   if isinstance(v,float):close(actual[k],v)
   else:assert actual[k]==v
 assert c['tokens']==len(rr) and c['physical_groups']==len(fs)
 for key,col in [('observed_per_token','observed_per_token'),('expected_per_token','expected_per_token'),('residual','residual')]:close(c['primary'][key],math.fsum(f[col] for f in fs)/len(fs))
 close(c['pooled']['observed_per_token'],sum(r['observed_pairs'] for r in rr)/len(rr));close(c['pooled']['expected_per_token'],math.fsum(r['expected_pairs'] for r in rr)/len(rr));close(c['pooled']['residual'],math.fsum(r['observed_pairs']-r['expected_pairs'] for r in rr)/len(rr));vals=[f['residual'] for f in fs];assert c['positive_folios']==sum(x>0 for x in vals) and c['negative_folios']==sum(x<0 for x in vals) and c['zero_folios']==sum(x==0 for x in vals)
 for fold,val in c['fold_residuals'].items():close(val,math.fsum(f['residual'] for f in fs if f['fold']==int(fold))/sum(f['fold']==int(fold) for f in fs))
 loo=[math.fsum(vals[:i]+vals[i+1:])/(len(vals)-1) for i in range(len(vals))];close(c['leave_one_out_min'],min(loo));close(c['leave_one_out_max'],max(loo));prior_obs=load('results/E051/v1/results.json')['configurations'][source+'|EVA_CODEPOINT'];close(c['primary']['observed_per_token'],Fraction(prior_obs['primary']['observed_per_token']));close(c['pooled']['observed_per_token'],Fraction(prior_obs['pooled']['observed_per_token']))
stream=io.StringIO();suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(m) for m in ['tests.test_markov_collision_moments','tests.test_word_termination']);test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(ROOT/'results/E052/v1/test_output.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful();dump(ROOT/'results/E052/v1/factorial_verification.json',certificates)
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),saved_models=10,moment_lengths=sum(c['lengths'] for c in certificates),original_probability_vectors=probvectors,numeric_checks=checks,tests=test.testsRun,verifier_sha256=sha('tools/verify_markov_collision_moments.py'),main_holdout_used=False);dump(ROOT/'results/E052/v1/validation.json',v);print(v)
