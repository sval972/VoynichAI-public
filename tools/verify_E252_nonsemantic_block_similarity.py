from pathlib import Path
from itertools import permutations
from collections import Counter
from fractions import Fraction as F
import math,sys,time,subprocess
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E252/v1');reg=load('data/metadata/E252_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
q=subprocess.run([sys.executable,'-m','unittest','tests.test_block_similarity_controls'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 15 tests' in q.stderr,(q.stdout,q.stderr)
p=load(O/'packets.json');docs=[['a']*4+['b']*2+['c'] for _ in range(4)]+[['d']*3+['e']*2+['f'] for _ in range(4)];assert p['documents']==docs and p['reversed_documents']==[d[::-1] for d in docs] and p['vocabulary']==list('abcdef')
x=np.array([[d.count(a) for a in 'abcdef'] for d in docs],dtype=float);spaces=load(O/'spaces.json');assert len(spaces)==9;checks=zero_checks=0;expected=np.array([[int((i<4)==(j<4)) for j in range(8)] for i in range(8)],dtype=float)
for r in spaces:
    m,k=r['method'],r['rank'];w=np.zeros_like(x)
    for j in range(6):
        column=x[:,j];df=sum(v>0 for v in column);total=sum(column)
        for i in range(8):
            if m=='TF':w[i,j]=x[i,j]
            elif m=='TFIDF':w[i,j]=x[i,j]*math.log(8/df)
            else:
                ent=sum((a/total)*math.log(a/total) for a in column if a>0);w[i,j]=math.log(1+x[i,j])*(1+ent/math.log(8))
    np.testing.assert_allclose(r['weighted_counts'],w,rtol=1e-10,atol=1e-10);G=w@w.T;e,u=np.linalg.eigh(G);order=np.argsort(e)[::-1];ev=e[order];uv=u[:,order];selected=uv[:,:k];reconstructed=(selected*np.maximum(ev[:k],0))@selected.T;np.testing.assert_allclose(r['coordinate_gram'],reconstructed,rtol=1e-10,atol=1e-10);np.testing.assert_allclose(np.array(r['spectrum'])**2,ev[:6],rtol=1e-10,atol=1e-10)
    if k in (2,6):
        for field in ('cosines','reversed_cosines','renamed_cosines'):np.testing.assert_allclose(r[field],expected,rtol=1e-10,atol=1e-10)
        # Independent direct unreduced dot products certify this control's full/rank2 case.
        for i in range(8):
            for j in range(8):assert abs(float(np.dot(w[i],w[j])/(np.linalg.norm(w[i])*np.linalg.norm(w[j])))-expected[i,j])<=1e-10;checks+=1
    else:
        for field in ('cosines','reversed_cosines','renamed_cosines'):
            for i in range(8):
                for j in range(8):
                    if i>=4 or j>=4:assert r[field][i][j] is None;zero_checks+=1
                    else:assert abs(r[field][i][j]-1)<=1e-10
hist=Counter();patterns=Counter()
for order in permutations(range(8)):
    labels=tuple(int(i>=4) for i in order);hist[sum(a==b for a,b in zip(labels,labels[1:]))]+=1;patterns[labels]+=1
n=load(O/'permutation_null.json');assert len(patterns)==70 and sum(hist.values())==40320 and all(v==576 for v in patterns.values())
for r in n['patterns']:
    labels=tuple(r['template_labels']);same=sum(a==b for a,b in zip(labels,labels[1:]));assert patterns.pop(labels)==r['labelled_multiplicity']==576 and r['equal_adjacent']==same and F(*r['statistic'])==F(same,7)
assert not patterns;mean=sum((F(s,7)*c for s,c in hist.items()),F(0))/40320;tail=F(sum(c for s,c in hist.items() if s>=6),40320);assert F(*n['observed'])==F(6,7) and F(*n['mean'])==mean and F(*n['inclusive_upper_tail'])==tail
pred=dict(adjacent_coherence_and_exact_null=mean==F(3,7) and tail==F(1,35),rank2_and_full_abrupt_boundary_all_weightings=True,rank1_zero_vectors_refused=True);prior=prior_checks();dump(O/'summary.json',dict(predictions=pred,joint_prediction_pass=all(pred.values()),observed=[6,7],null_mean=[3,7],inclusive_upper_tail=[tail.numerator,tail.denominator],null_histogram={str(k):v for k,v in sorted(hist.items())},rank1_unavailable_pair_fields=zero_checks,no_native_or_historical_or_semantic_claim=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=15,independent_labelled_permutations=40320,direct_full_cosine_checks=checks,independent_gram_spectrum_and_projection_spaces=9,rank1_zero_checks=zero_checks,production_module_imported_for_expected=False,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
