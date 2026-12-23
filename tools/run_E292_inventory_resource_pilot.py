from pathlib import Path
from fractions import Fraction as F
import sys,time,gc,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from src.statistics.sparse_spelling_rule_channel import SparseRuleDecoder
T=time.perf_counter();O=Path('results/E292/v1');reg=load('data/metadata/E292_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_sparse_spelling_rule_channel.py');f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==31
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');inventories=readgz('results/E291/v1/rule_inventories.jsonl.gz');inputs={v:readgz(p) for v,p in [('OLD100','results/E280/v1/candidate_rows.jsonl.gz'),('EXPANDED1000','results/E290/v1/candidate_rows.jsonl.gz')]};resources=[];bindings=0;observations=0
for inventory in inventories:
    fold=inventory['fold'];variant=inventory['variant'];label=inventory['inventory'];lex=lexicons[fold];prior=[(r['word'],F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']];rules=tuple((r['spelling'],r['unit']) for r in inventory['rules']);decoder=SparseRuleDecoder(prior,lex['marker_units'],8,rules,F(1,1000),150000,100000);theta=[0.]*len(rules);rows=[r for r in inputs[variant] if r['fold']==fold];data=[(r['surface'],r['count']) for r in rows];start=time.perf_counter();cold=decoder.expectation(data,theta);coldseconds=time.perf_counter()-start;start=time.perf_counter();warm=decoder.expectation(data,theta);warmseconds=time.perf_counter()-start;assert cold==warm
    for row,record in zip(rows,warm['records']):assert sorted(record['posterior'])==sorted(record['conditional_probabilities'])==row['candidates'];bindings+=len(row['candidates']);observations+=1
    filename=f'fold_{fold}_{variant}_{label}.jsonl.gz';savegz(O/filename,[encode(dict(fold=fold,variant=variant,inventory=label,rules=rules,units=lex['marker_units'],bound=8,background=F(1,1000),theta=theta,statistics=warm,cold_statistics=cold,cold_warm_repeat_exact=True))]);resource=dict(fold=fold,variant=variant,inventory=label,rules=len(rules),groups=len(rows),occurrences=sum(n for raw,n in data),candidate_bindings=sum(len(r['candidates']) for r in rows),signature_groups=sum(len(g['groups']) for g in decoder.groups.values()),cold_seconds=coldseconds,warm_seconds=warmseconds,memory=memory(),path=str(O/filename).replace('\\','/'));resources.append(resource);dump(O/'resources_progress.json',resources);print(resource,flush=True);del cold,warm,decoder;gc.collect()
    if time.perf_counter()-T>1200:raise RuntimeError('registered twenty-minute producer cap')
dump(O/'resources.json',resources);assert len(resources)==20 and observations==6990 and bindings==749632;mem=memory();seconds=time.perf_counter()-T;pred=dict(all20_complete_exact_cold_warm_repeat=True,peak_working_set_lt1point5GiB=mem['peak_working_set_bytes']<1.5*2**30,all_warm_fold_expectations_lt5seconds=max(r['warm_seconds'] for r in resources)<5,producer_seconds_lt180=seconds<180)
dump(O/'summary.json',dict(fold_inventory_expectations=20,observation_records=observations,candidate_bindings=bindings,all_rules_including_annotation_mismatches_retained=True,no_parameter_fitting_or_target_native_reads=True,predictions=pred,joint_operational_pass=all(pred.values()),max_warm_seconds=max(r['warm_seconds'] for r in resources),seconds=seconds,memory=mem));print(dict(status='producer complete',predictions=pred))
