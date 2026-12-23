from pathlib import Path
from collections import Counter
from fractions import Fraction as F
import sys,time,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from src.statistics.wildcard_abbreviation_channel import FiniteLexiconInverse,WildcardInverseLimit
T=time.perf_counter();O=Path('results/E280/v1');reg=load('data/metadata/E280_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_wildcard_abbreviation_channel.py');result=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=result.testsRun,errors=len(result.errors),failures=len(result.failures),pass_=result.wasSuccessful()));assert result.wasSuccessful()
source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');models=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];selection=load('results/E278/v1/fit_selection.json');rows=[];lexicons=[];processes=[]
assert [m['fold'] for m in models]==list(range(5))
try:
    with (O/'candidate_rows_progress.jsonl').open('x',encoding='utf-8') as progress:
        for model,sel in zip(models,selection):
            fold=model['fold'];assert sel['fold']==fold and len(sel['source_indices'])==100 and not set(sel['source_indices'])&set(model['target_source_indices'])
            wc=Counter(source[i]['dipl'] for i in model['fitting_source_indices']);units=tuple(sorted({e[2] for e in model['model']['markers']}));den=2*sum(wc.values())+len(wc)
            lexicons.append(dict(fold=fold,marker_units=units,maximum_consumption=8,lexical_denominator=den,word_counts=[dict(word=w,count=n) for w,n in sorted(wc.items())],source_prior_closed_and_annotated_in_aggregate=True));savegz(O/'fold_lexicons_progress.jsonl.gz',lexicons)
            inverse=FiniteLexiconInverse(tuple(wc),units,8,max_states=150000,max_candidates=100000);counts=Counter(source[i]['facs'] for i in sel['source_indices']);start=time.perf_counter()
            for raw,count in sorted(counts.items()):
                if time.perf_counter()-T>600:raise RuntimeError('registered ten-minute phase cap')
                begin=time.perf_counter()
                try:
                    candidates,states=inverse.candidates(raw);prior_mass=F(sum(2*wc[w]+1 for w in candidates),den)
                    row=dict(fold=fold,surface=raw,count=count,status='COMPLETE',candidates=candidates,visited_states=states,lexical_prior_mass=prior_mass,seconds=time.perf_counter()-begin)
                except WildcardInverseLimit as e:row=dict(fold=fold,surface=raw,count=count,status='RESOURCE_LIMIT',reason=str(e),candidates=None,visited_states=None,lexical_prior_mass=None,seconds=time.perf_counter()-begin)
                row=encode(row);rows.append(row);progress.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');progress.flush()
                dump(O/'progress.json',dict(groups=len(rows),fold=fold,seconds=time.perf_counter()-T))
            processes.append(dict(fold=fold,observed_groups=len(counts),occurrences=sum(counts.values()),lexicon_words=len(wc),trie_nodes=len(inverse.children),cached_descendant_roots=len(inverse.descendant_cache),cached_descendant_entries=sum(len(v) for v in inverse.descendant_cache.values()),seconds=time.perf_counter()-start));dump(O/'fold_resources_progress.json',processes)
            print(processes[-1],flush=True)
except Exception as e:
    savegz(O/'incomplete_rows.jsonl.gz',rows);dump(O/'incomplete.json',dict(reason=repr(e),groups=len(rows),folds=len(processes),gates_not_scored=True,seconds=time.perf_counter()-T));raise
assert len(rows)==400 and len(processes)==5;savegz(O/'candidate_rows.jsonl.gz',rows);savegz(O/'fold_lexicons.jsonl.gz',lexicons);dump(O/'fold_resources.json',processes)
complete=[r for r in rows if r['status']=='COMPLETE'];bindings=sum(len(r['candidates']) for r in complete);maximum=max([0]+[len(r['candidates']) for r in complete]);empty=sum(not r['candidates'] for r in complete)
pred=dict(all_400_groups_complete_without_limits=len(complete)==400,all_selected_training_observations_supported=len(complete)==400 and empty==0,candidate_budget_max10000_total500000=len(complete)==400 and maximum<=10000 and bindings<=500000)
dump(O/'summary.json',dict(groups=len(rows),completed_groups=len(complete),resource_limit_groups=len(rows)-len(complete),empty_support_groups=empty,total_candidate_bindings=bindings,max_candidates_per_observation=maximum,training_occurrences=sum(r['count'] for r in rows),max_visited_states=max([0]+[r['visited_states'] for r in complete]),fold_resources=processes,predictions=pred,joint_operational_pass=all(pred.values()),maximum_consumption_development_informed=True,known_marker_literal_and_closed_lexicon_supervision=True,no_fits_target_decoding_or_native_claim=True,seconds=time.perf_counter()-T));print(load(O/'summary.json'))
