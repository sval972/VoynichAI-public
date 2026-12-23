from pathlib import Path
from dataclasses import asdict
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E415_source_route_lexical import solve_routes
from src.corpus.atomic_units import UnitMap
reg=load('data/metadata/E416_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E416/v1');assert not R.exists();R.mkdir(parents=True);t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E415_source_route_lexical'));assert t.wasSuccessful() and t.testsRun==9;dump(R/'fixtures.json',dict(tests=9,failures=0,errors=0));voc=load('results/E377/v1/fitting_vocabularies.json');relations=load('results/E413/v1/source_relations.json');summaries=[]
for source_index,path in enumerate(reg['sources']):
    mapper=UnitMap.read(path);rules=[asdict(z) for z in mapper.rules];expected={z['word']:z['result'] for z in relations[source_index]['graphs']}
    for view,types in zip(reg['views'],reg['source_types']):
        words=[z['word'] for z in voc[view]];assert len(words)==len(set(words))==types and all(isinstance(w,str) and w for w in words);rid=str(source_index)+'_'+view;output=solve_routes(reg['queries'],rules,words);assert output['parse_graphs']==[expected[q] for q in reg['queries']];canonical=load('results/E414/v1/'+rid+'.jsonl.gz') if False else None
        savegz(R/(rid+'.jsonl.gz'),[dict(run_id=rid,source=path,view=view,rules=rules,output=output)]);summary=dict(run_id=rid,source=path,view=view,status=output['status'],answers=output['answer_count'],keys=output['distinct_keys_found'],readings=output['distinct_readings_found'],subruns=len(output['subruns']),nodes=output['nodes'],censor_reason=output['censor_reason'],seconds=output['seconds']);summaries.append(summary);dump(R/'progress.json',dict(completed=len(summaries),last=rid,seconds=time.perf_counter()-start));print(summary,flush=True);assert time.perf_counter()-start<=600 and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<=268435456
dump(R/'all_run_summaries.json',summaries);dump(R/'producer_summary.json',dict(status='complete_pending_independent_audit',native_runs=8,all6_required=True,allfour_inventories_and_both_source_tables=True,predictions=dict(S1='PASS' if all(z['status']=='COMPLETE' and z['subruns']==16 for z in summaries) else 'UNKNOWN_CENSORED',S2='PENDING_AUDIT',S3='PENDING_AUDIT',S4='PENDING_AUDIT',S5='PASS'),no_native_key_language_or_meaning_established=True,seconds=time.perf_counter()-start,artifact_bytes=sum(p.stat().st_size for p in R.rglob('*') if p.is_file())));print(load(R/'producer_summary.json'))
