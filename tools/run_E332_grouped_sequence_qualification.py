from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E326_control_spec import CASES
from tools.E282_process_memory import memory
from src.statistics.grouped_exact_sequence_probability import GroupedExactProfiles,fraction_receipt
T=time.perf_counter();reg=load('data/metadata/E332_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E332/v1');assert not R.exists();R.mkdir(parents=True)
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E332_grouped_exact_sequence_probability'));assert test.wasSuccessful() and test.testsRun==20
dump(R/'fixtures.json',dict(tests=20,failures=0,errors=0,pass_=True))
def summarize(m,obs):
 r=m.evaluate(obs)
 return dict(counts=r['counts'],sequence_length=r['sequence_length'],sequence_probability=fraction_receipt(r['sequence_probability']),maximum_profile_probability=fraction_receipt(r['maximum_profile_probability']),groups=[dict(denominator=g['denominator'],profile_indices=g['profile_indices'],weighted_probability=fraction_receipt(F(g['weighted_numerator'],g['sequence_denominator'])),maximum_probability=fraction_receipt(F(g['maximum_numerator'],g['sequence_denominator']))) for g in r['groups']])
nodes=0
for ci,case in enumerate(CASES):
 width=len(case['rows'][0]);m=GroupedExactProfiles(case['rows'],(3,1));records=[]
 for n in range(case['length']+1):
  for obs in product(range(width),repeat=n):records.append(dict(observations=obs,result=summarize(m,obs)));nodes+=1
 savegz(R/f'case_{ci}.jsonl.gz',encode(records));dump(R/'progress.json',dict(toy_cases=ci+1,nodes=nodes,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
rows={name:tuple(tuple(F(*p) for p in r['conditional']) for r in readgz(path)) for name,path in (('NULL48','results/E324/v1/candidate_profiles.jsonl.gz'),('ALT432','results/E331/v1/alternative_profiles.jsonl.gz'))};models={name:GroupedExactProfiles(value,(24,)*len(value)) for name,value in rows.items()}
bench=[]
for n in (0,1,2,8,64,192,512):
 for pattern in ('ZERO','LAST','CYCLE'):
  obs=tuple(0 if pattern=='ZERO' else 20 if pattern=='LAST' else i%21 for i in range(n))
  for name,m in models.items():bench.append(dict(length=n,pattern=pattern,model=name,result=summarize(m,obs)))
  savegz(R/f'benchmark_{n}_{pattern}.jsonl.gz',encode(bench[-2:]));dump(R/'progress.json',dict(nodes=nodes,benchmarks=len(bench),length=n,pattern=pattern,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
assert nodes==982 and len(bench)==42;elapsed=time.perf_counter()-T;mem=memory();dump(R/'producer_summary.json',dict(status='complete_ungraded',nodes=982,scientific_fixtures=20,long_sequences=21,long_model_records=42,main_probability_receipts=84,input_profiles={name:len(value) for name,value in rows.items()},group_counts={name:len(m.groups) for name,m in models.items()},seconds=elapsed,memory=mem,operational=elapsed<=300 and mem['peak_working_set_bytes']<2**30,registration_sha256=sha('data/metadata/E332_preregistration.json'),no_new_draws_native_or_power=True));print('982 exact toy records and 42 long-profile math/resource records saved')
