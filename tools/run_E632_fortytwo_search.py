from pathlib import Path
import sys,time,io,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.word_pattern_support import PatternCache,compile_tables
from src.statistics.finite_support_table_bitset_decision import decide_tables
p=load('data/metadata/E632_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E632/v1');out.mkdir(parents=True,exist_ok=False);(out/'cases').mkdir();(out/'cache_snapshots').mkdir();start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(p['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==32
models=load('results/E631/v1/models.json');assert len(models)==32;cache=PatternCache();paths=[];counts=collections.Counter();tablecounts=collections.Counter();halt=None
def cache_rows():return [dict(word_pattern=list(k[0]),raw_pattern=list(k[1]),L=k[2],result=v) for k,v in cache.entries.items()]
for m in models:
    if time.monotonic()-start>=2400 or Path(p['stop_marker']).exists():break
    s=m['spec'];t=compile_tables(s,cache)
    if t['status']=='COMPLETE':
        if t['original_capacity_impossible']:r=dict(status='IMPOSSIBLE',witness=None,negative_certificate='ORIGINAL_CAPACITY')
        else:r=decide_tables(s['unit_inventory'],s['atom_alphabet'],[[row['bindings'] for row in g['rows']] for g in t['tables']],max_codeword_length=s['max_codeword_length'],max_nodes=100000,max_states=100000,max_seconds=15)
    else:r=dict(status='UNKNOWN_CENSORED',witness=None,stop_reason='INCOMPLETE_TABLES')
    path=out/'cases'/(m['model_id']+'.jsonl.gz');savegz(path,[dict(model_id=m['model_id'],kind=m['kind'],tables=t,result=r,no_old_supplied_word_or_teacher_seed=True)]);paths.append(path.as_posix());counts[r['status']]+=1;tablecounts[t['status']]+=1
    if m['kind']=='KNOWN_BLIND_BASE' and r['status']=='IMPOSSIBLE':halt='KNOWN_CONTROL_REJECTED'
    if len(paths)%4==0:savegz(out/'cache_snapshots'/('after_'+str(len(paths)).zfill(2)+'.jsonl.gz'),cache_rows())
    dump(out/'progress.json',dict(processed=len(paths),counts=dict(counts),tables=dict(tablecounts),cache_entries=len(cache.entries),seconds=time.monotonic()-start,halt=halt));print(dict(model=m['model_id'],kind=m['kind'],table=t['status'],rows=t.get('rows'),status=r['status'],seconds=time.monotonic()-start),flush=True)
    if halt:break
savegz(out/'canonical_patterns.jsonl.gz',cache_rows());size=sum(x.stat().st_size for x in out.rglob('*') if x.is_file());assert size<314572800;dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt else 'COMPLETE_EXECUTION' if len(paths)==32 else 'CENSORED',processed=len(paths),counts=dict(counts),table_counts=dict(tablecounts),case_paths=paths,cache_entries=len(cache.entries),cache_hits=cache.hits,fixtures=32,artifact_bytes=size,seconds=time.monotonic()-start,halt=halt,no_old_supplied_word_or_teacher_seed=True));assert not halt
