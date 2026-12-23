from pathlib import Path
import sys,time,itertools,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E414_atomic_unit_lexical import solve_units
from src.corpus.atomic_units import UnitMap
reg=load('data/metadata/E414_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E414/v1');assert not R.exists();R.mkdir(parents=True);t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E414_atomic_unit_lexical'));assert t.wasSuccessful() and t.testsRun==8;dump(R/'fixtures.json',dict(tests=8,errors=0,failures=0));queries=[list(z) for n in range(1,4) for z in itertools.product(['A1','Q1'],repeat=n)];dictionary=['A','B','AA','AB','BA','BB'];finite=[]
for mask in range(1,64):
    words=[w for i,w in enumerate(dictionary) if mask>>i&1]
    for pair in itertools.combinations(range(14),2):
        output=solve_units([queries[i] for i in pair],words);assert output['status']=='COMPLETE';finite.append(dict(case_id=len(finite),mask=mask,pair=list(pair),words=words,output=output))
assert len(finite)==5733;savegz(R/'finite_cases.jsonl.gz',finite);voc=load('results/E377/v1/fitting_vocabularies.json');relations=load('results/E413/v1/source_relations.json');summaries=[]
for source_index,path in enumerate(reg['sources']):
    mapper=UnitMap.read(path);units=[mapper.encode(q)[0] for q in reg['queries']];expected={z['word']:z['canonical_codes'] for z in relations[source_index]['graphs']};assert units==[expected[q] for q in reg['queries']]
    for view,types in zip(reg['views'],reg['source_types']):
        words=[z['word'] for z in voc[view]];assert len(words)==types;output=solve_units(units,words);rid=str(source_index)+'_'+view;savegz(R/(rid+'.jsonl.gz'),[dict(run_id=rid,source=path,view=view,queries=reg['queries'],output=output)]);summary=dict(run_id=rid,source=path,view=view,status=output['status'],keys=output['key_count'],root_counts=output['raw_result']['root_candidate_counts'],nodes=output['raw_result']['nodes'],historical_truth='UNKNOWN');summaries.append(summary);dump(R/'progress.json',dict(completed=len(summaries),last=rid,seconds=time.perf_counter()-start));print(summary,flush=True);assert time.perf_counter()-start<=300 and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<=268435456
dump(R/'all_run_summaries.json',summaries);dump(R/'producer_summary.json',dict(status='complete_pending_independent_audit',finite_cases=5733,native_runs=8,predictions=dict(C1='PENDING_AUDIT',C2='PASS',C3='PASS' if all(z['status']=='COMPLETE' for z in summaries) else 'UNKNOWN_CENSORED',C4='PENDING_AUDIT',C5='PASS'),seconds=time.perf_counter()-start,no_native_key_language_or_meaning_established=True));print(load(R/'producer_summary.json'))
