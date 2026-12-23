from pathlib import Path
import sys,json,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for s in ['data/metadata/LR062_preregistration.json','data/metadata/LR062_ordinary_article_binding.json','data/metadata/LR062_observation_freeze.json']:verify_bindings(load(s)['bindings'])
check_guard('LR062_SAME_ARTICLE_BOUNDED_HTML');l=load('data/metadata/LR062_request_ledger.json');assert l['queries']==0 and l['opens']==3 and l['finds']==3 and len(l['operations'])==4 and l['open_budget_closed'] and l['no_image_or_media_asset_requests'];r=load('literature/raw/LR062/primary_article_v1_receipt.json');assert r['status']=='REFUSED_OR_UNAVAILABLE' and r['error']['type']=='HTTPError' and '404' in r['error']['message'] and r['verified_TLS'] and r['no_retry']
def text(path):
    value=load(path);return value if isinstance(value,str) else json.dumps(value,ensure_ascii=False)
source=text('literature/raw/LR062/web_call02.json');finds=text('literature/raw/LR062/web_call03.json');obs=load('data/metadata/LR062_review_observations.json');assert obs['source_URL'] in source and 'September 8, 2024' in source
for token in ['show-through','offset','Technical Details','calibration','median','key']:assert token in source or token in finds,token
for token in ['Technical Details','offset','not provide a key']:assert token in finds
assert len(re.findall(r'\S+',obs['source_derived_paraphrase']))<=100 and obs['source_claims_not_physical_replication'] and obs['marginal_alphabets_not_adopted_as_key_hand_or_original_script_truth'] and obs['broad_simple_substitution_rejection_in_source_not_adopted_as_our_proof'];e=load('data/metadata/LR062_documentary_exposure.json');assert e['no_native_source_figure_rendered_or_payload_acquired'] and e['no_new_corpus_native_text_or_shape_anchor_adopted'] and e['existing_TRAIN_VAL_FINAL_roles_unchanged'];assert 'Ran 4 tests' in Path('logs/storage_resume_2026_10_03/LR062_SAME_ARTICLE_BOUNDED_HTML.log').read_text(encoding='utf8')
dump(Path('results/LR062/independent_review_scope_audit.json'),dict(status='pass_bounded_primary_optical_review_scope',queries=0,opens=3,finds=3,source_paraphrase_words=len(obs['source_derived_paraphrase'].split()),original404_and_web_failure_preserved=True,successful_primary_article_representation_not_original_HTML_bytes=True,source_clause_support_and_ledger_checked=True,no_native_example_adoption=True));print(dict(status='pass',source_words=len(obs['source_derived_paraphrase'].split())))
