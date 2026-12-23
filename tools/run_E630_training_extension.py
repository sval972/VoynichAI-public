from pathlib import Path
from datetime import datetime,timezone
import sys,time,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.shared_training_word_selection import select_types
from tools.E413_unit_parse_relation import relation
p=load('data/metadata/E630_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E630/v1');out.mkdir(parents=True,exist_ok=False);start=time.monotonic();stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_shared_training_word_selection'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==7
selection=select_types(readgz('results/E030/v1/records.jsonl.gz'),load('data/metadata/folio_split.json'),excluded=load('data/metadata/E501_preregistration.json')['queries'],limit=p['limit'],min_count=p['min_count'],min_groups=p['min_groups']);references=selection.pop('selected_token_references');dump(out/'selection.json',selection);savegz(out/'selected_occurrences.jsonl.gz',references);routes=[]
for source in load('results/E413/v1/source_relations.json'):
    for word in selection['selected_words']:
        r=relation(word,source['scoped_rules'],path_cap=p['path_cap'],node_cap=p['node_cap']);assert r['graph_complete'];routes.append(dict(source=source['source'],word=word,result=r,negative_allowed_only_if_paths_complete=r['paths_complete'],no_intrinsic_unit_claim=True))
dump(out/'source_option_routes.json',routes);exposure=Path('data/metadata/E630_TRAIN_exposure.json');assert not exposure.exists();dump(exposure,dict(created_utc=datetime.now(timezone.utc).isoformat(),basis='Existing TRAIN-only E030 strict prose records, locus-matched separate witnesses',selected_words=selection['selected_words'],cohort_loci=selection['cohort_loci'],protected_rows_used=0,training_folio_groups=sorted({r['folio_group'] for rs in selection['membership'].values() for r in rs}),already_exposed_training_source=True,no_physical_word_alignment_or_witness_merge=True));assert time.monotonic()-start<=p['max_seconds'];dump(out/'summary.json',dict(status='COMPLETE_PENDING_AUDIT',selected_words=selection['selected_words'],cohort_loci=selection['cohort_loci'],eligible_types=len(selection['ranking']),selected_occurrences=len(references),source_route_records=len(routes),complete_routes=sum(r['result']['paths_complete'] for r in routes),censored_routes=sum(not r['result']['paths_complete'] for r in routes),seconds=time.monotonic()-start,no_cipher_or_language_claim=True));print(load(out/'summary.json'))

old=load('results/E609/v1/selection.json');new=load(out/'selection.json');assert new['selected_words'][:12]==old['selected_words'] and len(new['selected_words'])==36
for field in ['ranking','selection_ledger','membership','cohort_loci']:assert new[field]==old[field]
dump(out/'extension_identity.json',dict(old_prefix=old['selected_words'],new24=new['selected_words'][12:],total_ranked_types=36,total_with_original_six=42,ranking_unchanged=True,already_exposed_TRAIN_not_holdout=True))
