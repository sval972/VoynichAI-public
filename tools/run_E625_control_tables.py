from pathlib import Path
import sys,time,unittest,io,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.word_pattern_support import PatternCache,compile_tables
from src.statistics.finite_support_table_decision import decide_tables
p=load('data/metadata/E625_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E625/v1');out.mkdir(parents=True,exist_ok=False);(out/'cases').mkdir();start=time.monotonic()
stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(p['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==27
models=[m for m in load('results/E622/v1/NATIVE/models.json') if m['kind']=='KNOWN_BLIND_BASE'];assert len(models)==16
cache=PatternCache();paths=[];counts=collections.Counter();table_counts=collections.Counter();halt=None
for m in models:
    if time.monotonic()-start>=1200 or Path(p['stop_marker']).exists():break
    s=m['spec'];t=compile_tables(s,cache)
    if t['status']=='COMPLETE':
        assert not t['original_capacity_impossible'];groups=[[row['bindings'] for row in g['rows']] for g in t['tables']]
        r=decide_tables(s['unit_inventory'],s['atom_alphabet'],groups,max_codeword_length=s['max_codeword_length'],max_seconds=15)
    else:r=dict(status='UNKNOWN_CENSORED',witness=None,stop_reason='INCOMPLETE_TABLES')
    path=out/'cases'/(m['model_id']+'.jsonl.gz');savegz(path,[dict(model_id=m['model_id'],kind=m['kind'],tables=t,result=r,no_old_or_teacher_search_seed=True)]);paths.append(path.as_posix());counts[r['status']]+=1;table_counts[t['status']]+=1
    if r['status']=='IMPOSSIBLE':halt='KNOWN_CONTROL_REJECTED'
    dump(out/'progress.json',dict(processed=len(paths),counts=dict(counts),tables=dict(table_counts),cache_entries=len(cache.entries),seconds=time.monotonic()-start,halt=halt));print(dict(model=m['model_id'],tables=t['status'],rows=t.get('rows'),status=r['status'],seconds=time.monotonic()-start),flush=True)
    if halt:break
savegz(out/'canonical_patterns.jsonl.gz',[dict(word_pattern=list(k[0]),raw_pattern=list(k[1]),L=k[2],result=v) for k,v in cache.entries.items()])
size=sum(x.stat().st_size for x in out.rglob('*') if x.is_file());assert size<157286400
dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt else 'COMPLETE_EXECUTION' if len(paths)==16 else 'CENSORED',processed=len(paths),counts=dict(counts),table_counts=dict(table_counts),case_paths=paths,cache_entries=len(cache.entries),cache_hits=cache.hits,artifact_bytes=size,fixtures=tr.testsRun,seconds=time.monotonic()-start,halt=halt,no_native_search=True,no_old_or_teacher_search_seed=True));assert not halt
