from pathlib import Path
from fractions import Fraction as F
import sys,time,json,gc,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from src.statistics.shared_lexicon_wildcard import SharedLexiconWildcard
T=time.perf_counter();O=Path('results/E282/v1');reg=load('data/metadata/E282_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_shared_lexicon_wildcard.py');f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==25
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');census=readgz('results/E280/v1/candidate_rows.jsonl.gz');rows=[];resources=[];expectations=[]
try:
    with (O/'observation_progress.jsonl').open('x',encoding='utf-8') as progress:
        for lex in lexicons:
            fold=lex['fold'];prior=[(r['word'],F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']]
            graph=SharedLexiconWildcard(prior,lex['marker_units'],8,max_states=300000,max_edges=3000000);theta=[0.]*len(graph.markers);local=[];start=time.perf_counter()
            for old in [r for r in census if r['fold']==fold]:
                if time.perf_counter()-T>900:raise RuntimeError('registered fifteen-minute resource phase cap')
                begin=time.perf_counter();stats=graph.observation_statistics(old['surface'],None,theta)
                row=encode(dict(fold=fold,surface=old['surface'],count=old['count'],statistics=stats,seconds=time.perf_counter()-begin,memory=memory()))
                rows.append(row);local.append(row);progress.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');progress.flush();dump(O/'progress.json',dict(groups=len(rows),fold=fold,seconds=time.perf_counter()-T,memory=memory()))
            construction=time.perf_counter()-start;begin=time.perf_counter();expectation=graph.expectation([(r['surface'],r['count']) for r in local],theta);elapsed=time.perf_counter()-begin
            assert encode(expectation['records'])==[r['statistics'] for r in local]
            expectations.append(encode(dict(fold=fold,markers=graph.markers,**{k:v for k,v in expectation.items() if k!='records'})))
            resource=dict(fold=fold,groups=len(local),occurrences=sum(r['count'] for r in local),states=sum(r['statistics']['states'] for r in local),edges=sum(r['statistics']['edges'] for r in local),candidate_bindings=sum(len(r['statistics']['posterior']) for r in local),max_states=max(r['statistics']['states'] for r in local),max_edges=max(r['statistics']['edges'] for r in local),construction_and_first_statistics_seconds=construction,warm_expectation_seconds=elapsed,memory=memory())
            resources.append(resource);savegz(O/'expectations_progress.jsonl.gz',expectations);dump(O/'fold_resources_progress.json',resources);print(resource,flush=True)
            del graph,expectation;gc.collect()
except Exception as e:
    savegz(O/'incomplete_rows.jsonl.gz',rows);dump(O/'incomplete.json',dict(reason=repr(e),groups=len(rows),folds=len(resources),gates_not_scored=True,seconds=time.perf_counter()-T,memory=memory()));raise
savegz(O/'observation_statistics.jsonl.gz',rows);savegz(O/'expectations.jsonl.gz',expectations);dump(O/'fold_resources.json',resources)
assert len(rows)==400 and len(resources)==5
identity=all(sorted(r['statistics']['posterior'])==old['candidates'] and abs(sum(r['statistics']['posterior'].values())-1)<1e-10 and abs(r['statistics']['evidence']-r['statistics']['root_backward_evidence'])<1e-10 for r,old in zip(rows,census))
peak=memory();pred=dict(all_400_compile_and_score_under_caps=True,same_complete_candidates_and_normalized_evidence=identity,warm_pass_le30s_and_peak_le3GiB=all(r['warm_expectation_seconds']<=30 for r in resources) and peak['peak_working_set_bytes']<=3*1024**3)
dump(O/'summary.json',dict(groups=400,occurrences=500,total_states=sum(r['states'] for r in resources),total_edges=sum(r['edges'] for r in resources),total_candidate_bindings=sum(r['candidate_bindings'] for r in resources),fold_resources=resources,memory=peak,predictions=pred,joint_operational_pass=all(pred.values()),uniform_only_no_fit_or_target_recovery=True,closed_annotated_in_aggregate_prior_and_known_literal_marker_supervision=True,bound8_development_informed=True,seconds=time.perf_counter()-T));print(dict(status='producer complete',predictions=pred))
