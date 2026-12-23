from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.short_token_contexts import selected_records,summarize,pair_contexts
import gzip,json,unittest
start=time.monotonic()
p=load('data/metadata/E656_preregistration.json')
verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E656_code_freeze.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_short_token_contexts.py')
result=unittest.TextTestRunner(verbosity=2).run(suite);assert result.wasSuccessful()
out=Path('results/E656/v1');out.mkdir(exist_ok=False)
dump(out/'scientific_tests.json',dict(all_complete=True,fixtures=result.testsRun))
records=[]
for r in read('results/E030/v1/records.jsonl.gz'):
    if Path(p['stop_marker']).exists():raise RuntimeError('STOP marker: no completed result')
    if time.monotonic()-start>p['phase_seconds']:raise TimeoutError('E656 phase cap')
    if r.get('view') in p['views'] and r.get('split')=='train':records.append(r)
selected=selected_records(records,p['views'],load('data/metadata/folio_split.json'))
refs=read('results/E596/v1/selected_token_references.jsonl.gz');types=load('results/E596/v1/types_by_witness.json');membership=load('results/E596/v1/locus_membership.json')
actualrefs={(r['view'],r['locus_id'],i,r['page'],r['folio_group'],w) for rs in selected.values() for r in rs.values() for i,w in enumerate(r['tokens'])}
assert len(actualrefs)==sum(len(r['tokens']) for r in records)
assert actualrefs=={(r['view'],r['locus_id'],r['token_index'],r['page'],r['folio_group'],r['word']) for r in refs}
for v in p['views']:
    assert set(types[v])=={w for r in selected[v].values() for w in r['tokens']}
    assert {(r['locus_id'],r['page'],r['folio_group']) for r in selected[v].values()}=={(r['locus_id'],r['page'],r['folio_group']) for r in membership[v]}
occ,summary=summarize(selected);pairs=pair_contexts(selected,p['views'])
def save(path,rows):
    with Path(path).open('wb') as f:
        with gzip.GzipFile(fileobj=f,mode='wb',mtime=0) as g:
            for row in rows:g.write((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'))
save(out/'all_short_occurrences.jsonl.gz',occ);save(out/'all_pair_decisions.jsonl.gz',pairs)
dump(out/'context_summary.json',summary)
dump(out/'pair_summary.json',dict(positions=len(pairs),status_counts=dict(collections.Counter(r['status'] for r in pairs)),block_reason_counts=dict(collections.Counter(reason for r in pairs for reason in r['reasons'])),corroborated_types=sorted({r['left']['word'] for r in pairs if r['status']=='CORROBORATED_FULL_LOCUS'})))
dump(out/'training_exposure.json',dict(all_records_reused_from_E030_train=True,views=p['views'],refs_verified=len(refs),no_new_protected_text_or_images=True,no_selection_exceptions_or_model_rerun=True,source_bindings=p['bindings']))
assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
dump(out/'execution.json',dict(status='COMPLETE',seconds=time.monotonic()-start))
print({v:{k:s[k] for k in ('tokens','loci','short_types','short_occurrences')} for v,s in summary.items()})

