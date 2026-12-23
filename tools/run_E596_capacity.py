from pathlib import Path
import sys,time,gzip,json,io,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.functional_vocabulary_capacity import assess_capacity
p=load('data/metadata/E596_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E596/v1');out.mkdir(parents=True,exist_ok=False);start=time.monotonic();stream=io.StringIO();tests=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_functional_vocabulary_capacity'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert tests.wasSuccessful() and tests.testsRun==5
split=load('data/metadata/folio_split.json');rows=[];groups={v:[] for v in p['views']};occurrences=[]
with gzip.open('results/E030/v1/records.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        r=json.loads(line)
        if r['view'] not in groups:continue
        assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'];groups[r['view']].append(r)
        for index,word in enumerate(r['tokens']):occurrences.append(dict(view=r['view'],word=word,locus_id=r['locus_id'],token_index=index,page=r['page'],folio_group=r['folio_group'],split='train'))
savegz(out/'selected_token_references.jsonl.gz',occurrences);vocab=load('results/E377/v1/fitting_vocabularies.json');types={};members={};summary=[]
for view,rs in groups.items():
    assert rs;words=sorted({word for r in rs for word in r['tokens']});types[view]=words;members[view]=[dict(locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group']) for r in rs]
    for lexview in p['vocabularies']:summary.append(dict(witness_view=view,vocabulary_view=lexview,loci=len(rs),folio_groups=len({r['folio_group'] for r in rs}),tokens=sum(len(r['tokens']) for r in rs),**assess_capacity([r['word'] for r in vocab[lexview]],words)))
dump(out/'types_by_witness.json',types);dump(out/'locus_membership.json',members);dump(out/'capacity_matrix.json',summary);seconds=time.monotonic()-start;assert seconds<=p['max_seconds'] and sum(s.stat().st_size for s in out.rglob('*') if s.is_file())<50*1024*1024;dump(out/'summary.json',dict(status='COMPLETE_PENDING_AUDIT',cells=8,excluded=sum(r['status']=='EXCLUDED_FIXED_FUNCTIONAL_VOCABULARY' for r in summary),seconds=seconds,no_protected_exposure=True,no_language_exclusion=True));print(summary)
