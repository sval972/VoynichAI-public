from pathlib import Path
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/LR039_scope_registration.json');sel=load('data/metadata/LR039_preview_url_freeze.json')
Path('results/LR039').mkdir(parents=True,exist_ok=True)
for source in (reg,sel):
    for p,h in source['bindings'].items():assert sha(p)==h,p
for tag in ('LR039_context_metadata_v1','LR039_context_images_v1'):check_guard(tag)
obsfile='data/metadata/LR039_context_observations_v1.json';obs=load(obsfile);assert load('data/metadata/LR039_context_observation_freeze.json')['observation_sha256']==sha(obsfile)
assert obs['view_budget_closed'] and len(obs['pages'])==5 and obs['total_whole_page_views']==5 and obs['source_summary_words']==len(obs['source_summary'].split())<=180 and obs['verbatim_quotes_words']==0
total=0
for p,o,s in zip(reg['selected_pages'],obs['pages'],sel['selected_previews']):
    assert o['selected_page']==p and s['scan']==p['scan'] and o['whole_views']==1
    for mode in ('metadata','image'):
        r=load(f'literature/raw/LR039/{mode}_request_page{p["printed"]}.json');assert r['status']==200 and r['within_cap'] and r['TLS_verification_enabled'] and r['TLS_verification_succeeded'] and r['no_retry'] and sha(r['path'])==r['sha256'];total+=r['bytes']
        if mode=='image':
            assert r['requested_url']==s['advertised_url'] and o['image_sha256']==r['sha256']
            with Image.open(r['path']) as im:assert list(im.size)==r['size']==o['actual_size']
assert total<=50*2**20
assert obs['primary_text_Munich_Paris_key_correspondence']==obs['primary_text_vowel_mismatch_explanation']=='NOT_FOUND_IN_SCOPE'
report='reports/LR039_HISTORICAL_KEY_CONTEXT_AND_PLATE_REPORT.md';text=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(Path('results/LR039/retention_validation.json'),dict(status='pass',prior_unique_E_hash_checks=len(prior),raw_total_bytes=total,metadata_requests=5,image_requests=5,all_statuses_200=True,all_sources_unchanged=True,view_budget_closed=True,not_independent_paleographic_verification=True))
dump(Path('results/LR039/predictions.json'),dict(P1='PASS',P2='NOT_FOUND_IN_SCOPE',P3='NOT_FOUND_IN_SCOPE',no_universal_absence_or_key_claim=True));dump(Path('results/LR039/report_validation.json'),dict(status='pass',report_sha256=sha(report),plain_language_complete=True))
extras=[p.as_posix() for parent in ('literature/raw/LR039','literature/notes') for p in Path(parent).rglob('*') if p.is_file() and (parent.endswith('LR039') or 'LR039' in p.name)]
extras+=['logs/E359_premature_commit_preflight.md']
note='LR039 remaining original Omont context: P1 PASS; P2/P3 NOT_FOUND_IN_SCOPE. Five advertised PD previews/5 metadata requests/5 whole views retained, corrected inserted-plate pagination before access. Paris plate/printed readings are potential supplied-key calibration, not verified Munich transfer. Guards clean; no new Voynich/protected corpus, budgets closed.'
print(dict(status='sealed',paths=seal('LR039',report,note,extras,'Bounded source-specific historical key context with facsimile exposure and all failures retained')))
