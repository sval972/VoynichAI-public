from pathlib import Path
from collections import Counter
import sys,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
O=Path('results/E214/v1');reg=load('data/metadata/E214_preregistration.json')
for p,h in {**reg['code'],**reg['inputs']}.items():assert sha(p)==h
assert sha(reg['protocol'])==reg['sha256'] and not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_stream_mass_certificates'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 13 tests' in q.stderr
messages=readgz('results/E212/v2/messages.jsonl.gz');expected=[]
def cmp(a,b):
 assert len(a)==len(b)==2 and all(type(x)is int for x in a+b) and a[1]>0 and b[1]>0
 v=a[0]*b[1]-b[0]*a[1];return (v>0)-(v<0)
def sum_le(a,b,c):return (a[0]*b[1]+b[0]*a[1])*c[1]<=c[0]*a[1]*b[1]
for f in sorted(Path('results/E212/v2/units').glob('*.json')):
 for j,z in enumerate(load(f)):
  r=z['result'];t=z['known_truth_weight'];s=r['selected_stream_weight'];total=r['total_weight'];b=r['best_path_weight'];truth=messages[z['message_index']]['truth'];same=r['selected_plaintext']==truth
  assert all(cmp(a,[0,1])>0 for a in (t,s,total,b));assert cmp(t,total)<=0 and cmp(s,total)<=0 and cmp(b,s)<=0
  assert (cmp(t,s)==0) if same else sum_le(t,s,total)
  c=cmp(s,t);half=cmp([2*t[0],t[1]],total);category='correct' if same else 'score_defect' if c>0 else 'search_defect' if c<0 else 'inconclusive_tie'
  assert len(truth)==z['target_length'] and len(r['selected_plaintext'])==z['decoded_length'] and same==z['exact']
  expected.append(dict(unit=z['unit'],arm_index=j,message_index=z['message_index'],source_path=f.as_posix(),**{x:z[x] for x in ('language','version','rate','kind','arm')},decoded_length_delta=len(r['selected_plaintext'])-len(truth),category=category,truth_cannot_be_mass_maximizer=not same and c>0,selected_cannot_be_mass_maximizer=not same and c<0,truth_unique_mass_maximizer_certified=half>0,truth_at_least_half=half>=0,truth_selected_mass_equal=c==0))
assert expected==load(O/'rows.json') and len(expected)==1504
strata=[];keys=('language','version','rate','kind','arm')
for key in sorted({tuple(z[x] for x in keys) for z in expected}):
 rr=[z for z in expected if tuple(z[x] for x in keys)==key]
 strata.append(dict(zip(keys,key),messages=len(rr),categories=dict(sorted(Counter(z['category'] for z in rr).items())),majority=sum(z['truth_unique_mass_maximizer_certified'] for z in rr),half=sum(z['truth_at_least_half'] for z in rr),equal_mass=sum(z['truth_selected_mass_equal'] for z in rr),length_delta=sum(z['decoded_length_delta'] for z in rr)))
assert strata==load(O/'strata.json') and len(strata)==64
summary=load(O/'summary.json');assert summary['categories']==dict(Counter(z['category'] for z in expected)) and summary['truth_majority_certificates']==sum(z['truth_unique_mass_maximizer_certified'] for z in expected)
assert summary['primary_score_defect_each_matching_source_version']==all(z['categories'].get('score_defect',0)>0 for z in strata if z['kind']=='natural' and z['rate']=='0.03' and z['arm']=='MATCHING_BIGRAM')
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=13,independent_integer_rational_comparisons=True,rows_exact=1504,strata_exact=64,source_strings_and_lengths=True,shared_classifier=False,known_E212_source_masses_already_independently_audited=True,prior_unique_hash_checks=len(prior)));print(load(O/'validation.json'))