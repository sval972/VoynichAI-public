from pathlib import Path
import sys,time,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E596_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E596_output_freeze.json')['bindings']);check_guard('E596_TRAIN_CAPACITY_MATRIX_V2');out=Path('results/E596/v1');start=time.monotonic();split=load('data/metadata/folio_split.json');selected={v:[] for v in p['views']};references=[]
with gzip.open('results/E030/v1/records.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        r=json.loads(line)
        if r['view'] not in selected:continue
        assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'];selected[r['view']].append(r)
        for i,w in enumerate(r['tokens']):references.append(dict(view=r['view'],word=w,locus_id=r['locus_id'],token_index=i,page=r['page'],folio_group=r['folio_group'],split='train'))
with gzip.open(out/'selected_token_references.jsonl.gz','rt',encoding='utf8') as f:assert references==[json.loads(line) for line in f]
types=load(out/'types_by_witness.json');members=load(out/'locus_membership.json');vocabs=load('results/E377/v1/fitting_vocabularies.json');matrix=load(out/'capacity_matrix.json');expected=[]
for view,rs in selected.items():
    assert len(rs)==len({r['locus_id'] for r in rs});observed=set(w for r in rs for w in r['tokens']);assert sorted(observed)==types[view];assert members[view]==[dict(locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group']) for r in rs]
    for lexview in p['vocabularies']:
        n=len(set(r['word'] for r in vocabs[lexview]));v=len(observed);expected.append(dict(witness_view=view,vocabulary_view=lexview,loci=len(rs),folio_groups=len({r['folio_group'] for r in rs}),tokens=sum(len(r['tokens']) for r in rs),status='EXCLUDED_FIXED_FUNCTIONAL_VOCABULARY' if v>n else 'NOT_EXCLUDED_BY_CARDINALITY',plaintext_types=n,observed_types=v,type_capacity_deficit=max(0,v-n),necessary_not_sufficient=True,requires_one_surface_word_per_plaintext_word=True,no_language_exclusion=True))
assert matrix==expected and 'Ran 5 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');assert time.monotonic()-start<=p['max_seconds'];dump(out/'independent_capacity_audit.json',dict(status='pass_independent_literal_training_counts',P1=True,P2=True,P3=True,P4=True,P5=True,cells=8,excluded=sum(r['observed_types']>r['plaintext_types'] for r in expected),witness_types={v:len(t) for v,t in types.items()},vocabulary_types={v:len(set(r['word'] for r in vocabs[v])) for v in p['vocabularies']},token_references=len(references),no_capacity_helper_import=True,no_protected_exposure=True,no_language_exclusion=True));print(dict(status='AUDITED',matrix=expected))
