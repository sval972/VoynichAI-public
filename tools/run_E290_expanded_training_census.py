from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import sys,time,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from src.statistics.wildcard_abbreviation_channel import FiniteLexiconInverse,WildcardInverseLimit
T=time.perf_counter();O=Path('results/E290/v1');reg=load('data/metadata/E290_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_wildcard_abbreviation_channel.py');f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==24
source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];old=load('results/E278/v1/fit_selection.json');lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');selections=[];coverage=[];rows=[];resources=[]
try:
    with (O/'candidate_progress.jsonl').open('x',encoding='utf-8') as progress:
        for model,previous,lex in zip(models,old,lexicons):
            fold=model['fold'];assert previous['fold']==lex['fold']==fold;ranked=sorted(model['fitting_source_indices'],key=lambda i:(sha256(('E278-unpaired-fit-v1\0'+source[i]['record_id']).encode('utf-8')).digest(),i));ids=ranked[:1000];assert len(ids)==1000 and ids[:100]==previous['source_indices'] and not set(ids)&set(model['target_source_indices'])
            selections.append(dict(fold=fold,source_indices=ids,record_ids=[source[i]['record_id'] for i in ids],prefix100_identical=True,held_page_disjoint=True));dump(O/'fit_selection_progress.json',selections)
            for unit in lex['marker_units']:coverage.append(dict(fold=fold,unit=unit,old100_raw_substring_occurrences=sum(unit in source[i]['facs'] for i in ids[:100]),expanded1000_raw_substring_occurrences=sum(unit in source[i]['facs'] for i in ids)))
            wc={r['word']:r['count'] for r in lex['word_counts']};inverse=FiniteLexiconInverse(tuple(wc),lex['marker_units'],8,max_states=150000,max_candidates=100000);counts=Counter(source[i]['facs'] for i in ids);begin=time.perf_counter()
            for raw,count in sorted(counts.items()):
                if time.perf_counter()-T>1200:raise RuntimeError('registered twenty-minute producer cap')
                candidates,states=inverse.candidates(raw);row=encode(dict(fold=fold,surface=raw,count=count,status='COMPLETE',candidates=candidates,visited_states=states,lexical_prior_mass=F(sum(2*wc[w]+1 for w in candidates),lex['lexical_denominator'])));rows.append(row);progress.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');progress.flush();dump(O/'progress.json',dict(fold=fold,groups=len(rows),seconds=time.perf_counter()-T))
            resources.append(dict(fold=fold,occurrences=sum(counts.values()),groups=len(counts),lexicon_words=len(wc),trie_nodes=len(inverse.children),candidate_bindings=sum(len(r['candidates']) for r in rows if r['fold']==fold),seconds=time.perf_counter()-begin,memory=memory()));dump(O/'fold_resources_progress.json',resources);print(resources[-1],flush=True)
except Exception as e:savegz(O/'incomplete_rows.jsonl.gz',rows);dump(O/'incomplete.json',dict(reason=repr(e),completed_folds=len(resources),groups=len(rows),gates_not_scored=True,seconds=time.perf_counter()-T));raise
savegz(O/'candidate_rows.jsonl.gz',rows);dump(O/'fit_selection.json',selections);savegz(O/'unit_coverage.jsonl.gz',coverage);dump(O/'fold_resources.json',resources);assert len(coverage)==148 and len(resources)==5 and sum(r['count'] for r in rows)==5000
counts=[sum(r['fold']==fold and r['expanded1000_raw_substring_occurrences']>0 for r in coverage) for fold in range(5)];oldcounts=[sum(r['fold']==fold and r['old100_raw_substring_occurrences']>0 for r in coverage) for fold in range(5)];bindings=sum(len(r['candidates']) for r in rows);mem=memory();seconds=time.perf_counter()-T;empty=sum(not r['candidates'] for r in rows)
pred=dict(complete_inverses_support_selection_and_held_page_separation=empty==0,positive_unit_entries_ge100=sum(counts)>=100,positive_units_ge15_every_fold=min(counts)>=15,resource_bindings_le3million_ram_lt1GiB_seconds_lt300=bindings<=3000000 and mem['peak_working_set_bytes']<2**30 and seconds<300)
dump(O/'summary.json',dict(training_occurrences=5000,groups=len(rows),total_candidate_bindings=bindings,max_candidates_per_observation=max(len(r['candidates']) for r in rows),max_visited_states=max(r['visited_states'] for r in rows),empty_support_groups=empty,all_fold_unit_entries=148,old_positive_unit_counts=oldcounts,expanded_positive_unit_counts=counts,raw_substring_availability_not_marker_segmentation=True,source_prior_and_units_unchanged=True,no_fitting_target_evaluation_or_native_reads=True,predictions=pred,joint_operational_pass=all(pred.values()),seconds=seconds,memory=mem));print(dict(status='producer complete',positive_unit_counts=counts,bindings=bindings,predictions=pred))
