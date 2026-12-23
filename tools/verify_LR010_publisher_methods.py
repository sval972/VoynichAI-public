"""Preserve and independently qualify LR010 indexed-primary documentary scope."""
from pathlib import Path
import json,hashlib,sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
R=Path('results/LR010/v1');R.mkdir(parents=True,exist_ok=False)
r=load('data/metadata/LR010_preregistration.json')
assert sha(r['protocol'])==r['sha256']
for p,h in r['inputs'].items():assert sha(p)==h
for eid in ('LR007','LR008','LR009'):
 for p,h in load(f'results/{eid}/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h
paths=sorted(Path('data/metadata').glob('LR010_web_search1_chunk*.json'));assert len(paths)==7
s=''.join(json.loads(p.read_text(encoding='utf-8-sig')) for p in paths)
combined=load('data/metadata/LR010_web_search1.json');assert isinstance(combined,str) and s==combined and len(s)==32553
opened=load('data/metadata/LR010_web_open1.json');assert isinstance(opened,str) and '(403) Forbidden' in opened
url='https://www.tandfonline.com/doi/full/10.1080/01611194.2025.2566408'
assert url in s and url in opened
assert 'Published online: 26 Nov 2025' in s
anchors=[
 ('design_criterion','minimally ambiguous decryptions','Introduction'),
 ('normalization','stripped of casing, Arabic numerals, diacritics, punctuation, and the original spacing','2.1'),
 ('table_frequency_fit','These proportions were determined by fitting a model','2.3'),
 ('finite_deck','When the deck is dealt out, the cards are shuffled and reset','2.3'),
 ('unigram_preference','decrypts them as such','2.5'),
 ('grammar_endpoint_discrepancy','slots 6–11','2.5'),
 ('grammar_second_endpoint','slots 6–12','2.5'),
 ('scratch_reencryption','initial encryption on scratch paper','2.7'),
 ('context_fallback','then test which decryption makes the most sense in context','2.7'),
 ('experiment_mixture','20 combined','3'),
 ('native_rank_derivation','directly derived from this fitting procedure','3.1/closing excerpt'),
 ('original_workbook','original Microsoft Excel implementations','Data availability')]
rows=[]
for key,fragment,section in anchors:
 i=s.index(fragment);rows.append(dict(key=key,section=section,tool_string_start=i,tool_string_end=i+len(fragment),fragment_sha256=hashlib.sha256(fragment.encode()).hexdigest(),primary_indexed_excerpt=True))
assert all(z['tool_string_start']>=0 for z in rows)
dump(R/'method_anchors.json',rows)
dump(Path('data/metadata/LR010_source_retention.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),source_url=url,access='ordinary web tool primary publisher indexed passages',raw_HTML_or_PDF_acquired=False,whole_article_examined=False,tool_results={'data/metadata/LR010_web_open1.json':sha('data/metadata/LR010_web_open1.json'),'data/metadata/LR010_web_search1.json':sha('data/metadata/LR010_web_search1.json')},chunks={p.as_posix():sha(p) for p in paths},requests=dict(opens=1,queries=2,cached_finds=0),full_HTML403_retained=True,main_PDF403_LR009_retained=True,original_workbook_unexamined=True,partial_indexed_tables_missing=True,unreviewed_latest_article_title_not_evidence=True,export_os206_command_length_failure_not_storage_fault=True))
dump(Path('data/metadata/LR010_documentary_exposure.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),role='DOCUMENTARY_PUBLIC_DISCOVERY',published_examples=['Virgil Aeneid opening worked example','Caesar De bello Gallico opening manual illustration','author combined Dante/Pliny Book16/Grosseteste/Latin herbal summaries','Voynich B top70 fit mentioned in prose'],new_native_folio_identity_selected=False,computational_native_or_closed_roles_exposed=False,examples_excluded_from_feature_design_key_selection_and_fresh_confirmation=True,scope='reading indexed primary passages only; no public example computation'))
prior=prior_checks()
dump(R/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),source_characters=len(s),exact_retained_chunk_checks=len(paths),anchors=len(rows),primary_URL_and_publication_verified=True,full_article_and_tables_not_claimed=True,prior_unique_hash_checks=len(prior)))
print(dict(status='pass',anchors=len(rows),retained_characters=len(s)))
