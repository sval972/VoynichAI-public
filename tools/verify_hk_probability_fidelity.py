"""E060 independent scoped counts, original-byte provenance, and metric decomposition."""
import sys,json,math,re,hashlib,io,unittest
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
from src.statistics.hk_measurement_reference import distributions,bhattacharyya,joint_decomposition
reg=load('data/metadata/E060_preregistration.json');prior=prior_checks();assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
start=load('results/E060/v1/started.json');assert start['created_utc']>reg['frozen_utc']
for p,h in start['hashes'].items():assert sha(p)==h
runtime=load('results/E060/v1/runtime_manifest.json')
for p,h in runtime['hashes'].items():assert sha(p)==h
assert sha(Path(runtime['perl_path']))==runtime['perl_sha256'];assert runtime['hash_seed']=='0' and runtime['perturb_keys']=='0'
assets={x['file']:x for x in load('data/metadata/L001_HK_source_manifest.json')['assets']};blobs=0
for name in ['ProbDist.pm','langid_probdist.pl','LICENCE']:
 original='data/raw/L001_sources/HK_code_'+name;copied='data/interim/E060_runtime/'+name;assert sha(original)==sha(copied);raw=(ROOT/copied).read_bytes();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==assets['HK_code_'+name]['git_blob_sha1'];blobs+=1
fixtures=load('data/metadata/E060_fixtures.json');files=load('results/E060/v1/fixture_files.json');module=load('results/E060/v1/module_results.json');checks=0
assert json.loads((ROOT/'results/E060/v1/module.stdout').read_text(encoding='utf-8'))==module

def close(actual,expected):
 global checks
 checks+=1
 if expected=='inf' or (isinstance(expected,float) and math.isinf(expected)):assert actual=='inf'
 else:assert abs(float(actual)-float(expected))<=1e-12,(actual,expected)
for case,record,out in zip(fixtures['fixtures'],files,module['fixtures']):
 assert case['id']==record['id']==out['id'];p=ROOT/record['path'];assert p.read_bytes()==case['text'].encode('utf-8') and sha(p)==record['sha256'] and p.stat().st_size==record['bytes'];reference=distributions(case['text'],case['remove'],case['threshold'])
 assert set(out['pattern'])==set(reference['pattern']) and set(out['length'])==set(reference['length']) and len(out['unigram'])==len(reference['unigram'])
 for a,b in zip(out['unigram'],reference['unigram']):close(a,b)
 for kind in ['pattern','length']:
  for k,v in reference[kind].items():close(out[kind][k],v)
assert len(module['fixtures'])==len(fixtures['fixtures'])==13
for case,out in zip(fixtures['distance_cases'],module['distances']):
 assert case['id']==out['id'];close(out['hash_distance'],bhattacharyya(case['p'],case['q']));p={str(i):x for i,x in enumerate(sorted(case['p'].values(),reverse=True))};q={str(i):x for i,x in enumerate(sorted(case['q'].values(),reverse=True))};close(out['array_distance'],bhattacharyya(p,q))
algebra=[]
for case,out in zip(fixtures['joint_cases'],module['joint']):
 assert case['id']==out['id'];d=joint_decomposition(case['p'],case['q']);close(out['distance'],d['distance']);close(d['joint_coefficient'],d['decomposed_coefficient']);assert d['conditional_overlap_loss']>=-1e-12;algebra.append(dict(id=case['id'],**d))
dump(ROOT/'results/E060/v1/joint_decomposition.json',algebra)
resolution=load('results/E060/v1/cli_argument_resolution.json');assert resolution['initial_check_failed'] and not resolution['original_source_changed'] and resolution['repair_sha256']==sha('tools/check_hk_cli_arguments_v2.py');assert json.loads(resolution['wildcard_argv'])==['-p','candidate_a.txt','candidate_b.txt'] and json.loads(resolution['explicit_argv'])==['-p','candidate_a.txt candidate_b.txt']
calls=load('results/E060/v1/processes.json')+load('results/E060/v1/cli_v2_processes.json');assert len(calls)==12 and sum(c['seconds'] for c in calls)<180
for c in calls:
 assert c['returncode']==0 and c['seconds']<30 and c['args'][0]==reg['perl'];assert sha('results/E060/v1/'+c['name']+'.stdout')==c['stdout_sha256'] and sha('results/E060/v1/'+c['name']+'.stderr')==c['stderr_sha256']
 assert not (ROOT/'results/E060/v1'/ (c['name']+'.stderr')).read_bytes()
cli_checks=[]
for mode in ['pattern','unigram']:
 decisions=[]
 for repeat in [1,2]:
  old=(ROOT/f'results/E060/v1/cli_{mode}_{repeat}.stdout').read_text(encoding='utf-8');text=(ROOT/f'results/E060/v1/cli_{mode}_{repeat}_v2.stdout').read_text(encoding='utf-8');assert 'Plaintext file(s): candidate_a.txt (candidate_a.txt)' in old
  assert 'Plaintext file(s): candidate_a.txt candidate_b.txt (candidate_a.txt candidate_b.txt)' in text
  matches=re.findall(r'^([0-9.]+)\tquery.txt\t(candidate_[ab].txt)$',text,re.M);assert matches==[('0.0000','candidate_a.txt'),('0.0000','candidate_b.txt')];line=next(x for x in text.splitlines() if x.startswith('RESULT:'));assert line.split('\t')[2]=='candidate_a.txt';decisions.append(line)
 assert decisions[0]==decisions[1];cli_checks.append(dict(mode=mode,equal_candidates=2,selected_first='candidate_a.txt',replay_decision_equal=True))
dump(ROOT/'results/E060/v1/cli_ties.json',cli_checks)
stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_hk_measurement_reference');test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(ROOT/'results/E060/v1/test_output.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful();v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),original_git_blobs=blobs,synthetic_files=13,numeric_checks=checks,joint_decompositions=4,cli_tie_runs=4,processes=len(calls),tests=test.testsRun,verifier_sha256=sha('tools/verify_hk_probability_fidelity.py'),native_text_accessed=False,original_dataset_replication=False);dump(ROOT/'results/E060/v1/validation.json',v);print(v)
