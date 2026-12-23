from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
import ast,json,re,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','file_selection_freeze']:verify_bindings(load('data/metadata/LR092_'+n+'.json')['bindings'])
for tag in ['LR092_PUBLIC_HEAD_METADATA','LR092_PINNED_TEXT_FILES']:check_guard(tag)
cfg=load('data/metadata/LR092_file_selection_freeze.json');root=Path('data/raw/external_methods/LR092/files');rows=load(root/'acquisition.json');assert len(rows)==4;trees={};texts={};inventory=[]
for chosen,r in zip(cfg['files'],rows,strict=True):
    assert r==load(root/r['name']/'receipt.json') and r['name']==chosen['path'] and r['commit']==cfg['commit'] and r['requested_url']==r['resolved_url']==chosen['url'] and r['attempt']==1 and r['status']==200 and r['complete']
    b=Path(r['path']).read_bytes();assert len(b)==r['bytes']<=262144 and sha256(b).hexdigest()==r['sha256'];text=b.decode('utf8');texts[r['name']]=text
    if r['name'].endswith('.py'):
        tree=ast.parse(text);trees[r['name']]=tree;functions=[dict(name=n.name,start_line=n.lineno,end_line=n.end_lineno) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))];imports=sorted({n.module or '' for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)}|{a.name for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names});inventory.append(dict(file=r['name'],sha256=r['sha256'],lines=len(text.splitlines()),functions=functions,imports=imports))
assert sum(r['bytes'] for r in rows)==146506
pinned=load('literature/raw/LR092/02_pinned_tree_metadata.json')['result'];assert cfg['commit'] in pinned and all(n in pinned for n in ['README.md','signatures_v27.py','grille.py','verifier.py']);assert 'signatures_v26.py' not in pinned
def segment(file,name):
    n=next(n for n in trees[file].body if isinstance(n,ast.FunctionDef) and n.name==name);return n,ast.get_source_segment(texts[file],n)
wanted={'signatures_v27.py':['make_greedy_tokenizer','pretokenize','parse_manuscript','end_start_pct_fast','bilateral_extremity_fast','_boundary_mi','mi_with_retention_fast','zipfian_boundary_test_fast','evaluate_corpus_fast','joint_profile_match','load_or_calibrate'],'verifier.py':['compute_adaptive_checks','load_or_calibrate'],'grille.py':['print_grille_interpretation']};witnesses=[]
for file,names in wanted.items():
    for name in names:
        n,s=segment(file,name);witnesses.append(dict(file=file,function=name,start_line=n.lineno,end_line=n.end_lineno,utf8_segment_sha256=sha256(s.encode('utf8')).hexdigest(),source_file_sha256=sha(root/file/'body.bin')))
assert any(isinstance(n,ast.Import) and any(a.name=='signatures_v26' for a in n.names) for n in trees['grille.py'].body)
_,tokenizer=segment('signatures_v27.py','make_greedy_tokenizer');assert 'tokens.append(word[i])' in tokenizer
_,metric=segment('signatures_v27.py','evaluate_corpus_fast');assert 'mi_orig' in metric and 'mi_shuf' in metric and 'mi_retention_pct' in metric and 'mi_class' not in metric and 'mi_within' not in metric
_,joint=segment('signatures_v27.py','joint_profile_match');_,verifier=segment('verifier.py','compute_adaptive_checks');assert 'gen_mi >= mi_min' in joint and 'mi_lo <= gen_mi <= mi_hi' in verifier and 'Zipfian' in joint and 'Intermediate' in joint
out=Path('results/LR092/v1');out.mkdir(parents=True,exist_ok=False);dump(out/'static_function_inventory.json',inventory);dump(out/'selected_source_witnesses.json',witnesses)
dump(out/'review_decisions.json',dict(commit=cfg['commit'],source_bytes=146506,files=4,no_external_code_executed=True,full_cli_reproduction_ready=False,required_module='signatures_v26',module_not_in_pinned_root_listing_or_acquired_files=True,missing_module_available_elsewhere='UNKNOWN',greedy_tokenizer_has_single_codepoint_fallback=True,total_and_shuffle_mi_present=True,class_decomposition_not_in_reviewed_metric_output=True,shape_gate_accepts_both_zipfian_and_intermediate=True,analysis_vs_verifier_mi_acceptance_rules_differ=True,analysis_vs_verifier_bilateral_rules_differ=True,cache_identity_not_bound_to_input_hash_in_reviewed_function=True,paper_exact_code_edition_linkage='UNKNOWN',reuse_license_grant='UNKNOWN',source_free_isolated_function_qualification='POSSIBLE_FUTURE_SEPARATE_SCOPE',no_native_benchmark_adopted=True))
dump(Path('data/metadata/LR092_public_documentary_exposure.json'),dict(utc=datetime.now(timezone.utc).isoformat(),role='PUBLIC_DOCUMENTARY_DISCOVERY_QUARANTINED',public_readme_synthetic_examples_and_native_reference_values_seen=True,source_code_native_constants_and_folio_map_seen=True,native_corpus_file_downloaded=False,protected_local_text_opened=False,no_feature_or_threshold_calibration_admitted=True,source_imported_or_executed=False,all_files_inert=True,metadata_page_retrievals=2,source_files=4,budgets_closed=True))
dump(Path('data/metadata/LR092_static_output_freeze.json'),dict(bindings={p.as_posix():sha(p) for p in out.iterdir()},before_any_source_execution=True))
dump(Path('results/LR092/retention_validation.json'),dict(all_complete=True,pinned_commit=cfg['commit'],raw_files=4,raw_bytes=146506,all_receipt_hashes_and_urls_verified=True,python_files_ast_parsed=3,selected_function_witnesses=len(witnesses),external_code_executed=False,native_files_acquired=0,budget_closed=True));print(dict(all_complete=True,files=4,bytes=146506,witness_functions=len(witnesses),cli_ready=False))
