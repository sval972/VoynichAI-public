from pathlib import Path
import sys,itertools,hashlib,time,subprocess
from fractions import Fraction
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E210/v1');r=load('data/metadata/E210_preregistration.json');assert not (O/'validation.json').exists() and all(sha(x)==h for x,h in r['code'].items());assert sha(r['protocol'])==r['sha256'];start=time.perf_counter();q=subprocess.run([sys.executable,'-m','unittest','tests.test_five_bit_null'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 12 tests' in q.stderr;books={'constant_blocks':['00000','11111'],'mixed_blocks':['00101','11010'],'full32':[f'{x:05b}' for x in range(32)]};saved=load(O/'exact_controls.json');enum=0;records=[];covrows=0;longrows=0

def F(z):return Fraction(z['numerator'],z['denominator'])
for name,words in books.items():
 N=len(words);bits=[[2*int(c)-1 for c in w] for w in words];assert saved[name]['codewords']==words;cov={}
 for h in range(41):
  total=Fraction(0)
  for phase in range(5):
   j=(phase+h)%5
   if phase+h<5:total+=Fraction(sum(w[phase]*w[j] for w in bits),N)
   else:total+=Fraction(sum(a[phase]*b[j] for a in bits for b in bits),N*N)
  cov[h]=total/5;assert cov[h]==F(saved[name]['covariances'][str(h)]);covrows+=1
 slope=Fraction(sum(sum(w)**2 for w in bits),N*5);assert slope==F(saved[name]['asymptotic_variance_slope'])
 for l in range(1,(7 if name=='full32' else 13)):
  mass=Fraction(0);mean=Fraction(0);second=Fraction(0);paths=0
  for phase in range(5):
   B=(phase+l+4)//5;weight=Fraction(1,5*N**B)
   for path in itertools.product(range(N),repeat=B):
    full=[bit for k in path for bit in bits[k]];value=sum(full[phase:phase+l]);assert len(full[phase:phase+l])==l;mass+=weight;mean+=value*weight;second+=value*value*weight;paths+=1
  assert mass==1 and mean==0 and second==F(saved[name]['variance_curve'][str(l)]);enum+=paths;records.append(dict(book=name,window=l,complete_block_paths=paths,probability_mass=str(mass),mean=str(mean),variance=str(second)))
 for l in range(1,1001):
  variance=sum((cov[abs(a-b)] if abs(a-b)<41 else Fraction(0) for a in range(min(l,5)) for b in range(min(l,5))),Fraction(0)) if l<5 else None
  if l>=5:variance=5*l-8 if name=='constant_blocks' else Fraction(l+8,5) if name=='mixed_blocks' else l
  assert variance==F(saved[name]['variance_curve'][str(l)]);longrows+=1
 assert all(cov[h]==0 for h in range(5,41))
dump(O/'exhaustive_oracle.json',records);archive=np.load(O/'generated_letters.npz',allow_pickle=False);cells=load(O/'simulation_cells.json');assert len(cells)==105;pos=0;keys=set()
for seed in range(210003,210008):
 a=np.random.default_rng(seed).integers(0,2,50000,dtype=np.uint8);b=np.random.default_rng(seed).integers(0,32,50000,dtype=np.uint8)
 for key,x in [(f'source2_{seed}',a),(f'source32_{seed}',b)]:np.testing.assert_array_equal(archive[key],x);keys.add(key)
 for name,words in books.items():
  source=b if name=='full32' else a;bits=np.fromiter((2*int(c)-1 for k in source for c in words[int(k)]),dtype=np.int8,count=250000)
  for l in (1,2,5,10,25,100,500):
   sums=np.convolve(bits.astype(np.int64),np.ones(l,dtype=np.int64),mode='valid');N=len(sums);S=int(sums.sum());Q=int(np.dot(sums,sums));value=Fraction(Q*N-S*S,N*N);z=cells[pos];pos+=1;assert z==dict(seed=seed,book=name,letters=50000,bits=250000,window=l,windows=N,sum_steps=S,sum_squared_steps=Q,centered_variance=dict(numerator=value.numerator,denominator=value.denominator),source_key=f"source{'32' if name=='full32' else '2'}_{seed}",source_bytes_sha256=hashlib.sha256(source.tobytes()).hexdigest(),encoded_bits_sha256=hashlib.sha256(bits.tobytes()).hexdigest())
 print(dict(verified_seed=seed,simulation_cells=pos,seconds=time.perf_counter()-start),flush=True)
assert set(archive.files)==keys;archive.close();pred=dict(constant_F2_100_above_white_null=F(saved['constant_blocks']['variance_curve']['100'])>100,mixed_F2_100_below_white_null=F(saved['mixed_blocks']['variance_curve']['100'])<100,full32_white_variance_all1000=all(F(saved['full32']['variance_curve'][str(l)])==l for l in range(1,1001)),all_books_covariance_zero_lags5through40=all(F(saved[name]['covariances'][str(h)])==0 for name in books for h in range(5,41)),same_IIDtwo_letter_source_retained=True,first_two_asymptotic_slopes_differ=F(saved['constant_blocks']['asymptotic_variance_slope'])!=F(saved['mixed_blocks']['asymptotic_variance_slope']));assert pred==load(O/'summary.json')['predicates'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=12,exhaustive_window_cases=len(records),complete_block_paths=enum,covariance_rows=covrows,long_variance_rows=longrows,regenerated_source_arrays=10,independent_convolution_simulation_cells=pos,all_exact_Fraction_or_integer=True,all_predicates_verified=6,no_native_corpus_or_heldout=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start));print(load(O/'validation.json'))
