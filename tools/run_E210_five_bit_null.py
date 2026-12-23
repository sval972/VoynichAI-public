from pathlib import Path
import sys,time,subprocess
from fractions import Fraction
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump,sha
from src.statistics.five_bit_null import covariance,variance,asymptotic_slope,bit_codes
from src.imaging.native_checkpoint_io import native_verified_npz
BOOKS={'constant_blocks':('00000','11111'),'mixed_blocks':('00101','11010'),'full32':tuple(format(i,'05b') for i in range(32))}
def ratio(f):return dict(numerator=f.numerator,denominator=f.denominator)
O=Path('results/E210/v1');r=load('data/metadata/E210_preregistration.json');assert not (O/'exact_controls.json').exists() and all(sha(x)==h for x,h in r['code'].items());assert sha(r['protocol'])==r['sha256'];start=time.perf_counter();q=subprocess.run([sys.executable,'-m','unittest','tests.test_five_bit_null'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 12 tests' in q.stderr;dump(O/'fixture_run.json',dict(returncode=q.returncode,stdout=q.stdout,stderr=q.stderr));exact={}
for name,book in BOOKS.items():exact[name]=dict(codewords=list(book),covariances={str(h):ratio(covariance(book,h)) for h in range(41)},variance_curve={str(l):ratio(variance(book,l)) for l in range(1,1001)},asymptotic_variance_slope=ratio(asymptotic_slope(book)))
dump(O/'exact_controls.json',exact);arrays={};rows=[]
for seed in range(210003,210008):
 source2=np.random.default_rng(seed).integers(0,2,50000,dtype=np.uint8);source32=np.random.default_rng(seed).integers(0,32,50000,dtype=np.uint8);arrays[f'source2_{seed}']=source2;arrays[f'source32_{seed}']=source32
 for name,book in BOOKS.items():
  source=source32 if name=='full32' else source2;bits=np.array(bit_codes(book),dtype=np.int8)[source].reshape(-1);prefix=np.r_[np.int64(0),np.cumsum(bits,dtype=np.int64)]
  for l in (1,2,5,10,25,100,500):
   sums=prefix[l:]-prefix[:-l];N=len(sums);S=int(sums.sum());S2=int((sums*sums).sum());value=Fraction(S2*N-S*S,N*N);rows.append(dict(seed=seed,book=name,letters=len(source),bits=len(bits),window=l,windows=N,sum_steps=S,sum_squared_steps=S2,centered_variance=ratio(value),source_key=f"source{'32' if name=='full32' else '2'}_{seed}",source_bytes_sha256=__import__('hashlib').sha256(source.tobytes()).hexdigest(),encoded_bits_sha256=__import__('hashlib').sha256(bits.tobytes()).hexdigest()))
native_verified_npz(O/'generated_letters.npz',arrays);dump(O/'simulation_cells.json',rows);pred=dict(constant_F2_100_above_white_null=variance(BOOKS['constant_blocks'],100)>100,mixed_F2_100_below_white_null=variance(BOOKS['mixed_blocks'],100)<100,full32_white_variance_all1000=all(variance(BOOKS['full32'],l)==l for l in range(1,1001)),all_books_covariance_zero_lags5through40=all(covariance(b,h)==0 for b in BOOKS.values() for h in range(5,41)),same_IIDtwo_letter_source_retained=True,first_two_asymptotic_slopes_differ=asymptotic_slope(BOOKS['constant_blocks'])!=asymptotic_slope(BOOKS['mixed_blocks']));dump(O/'summary.json',dict(predicates=pred,fixture_tests=12,books=3,covariance_rows=123,exact_variance_rows=3000,simulation_cells=len(rows),generated_source_arrays=10,letters_per_source=50000,overlapping_windows_not_independent_trials=True,no_native_corpus_or_heldout=True,constant_amplitude_not_exponent_change=True,seconds=time.perf_counter()-start));print(load(O/'summary.json'))
