from pathlib import Path
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
regs=[load(p) for p in ('data/metadata/LR038_scope_registration.json','data/metadata/LR038_selected_article_page_freeze.json','data/metadata/LR038_original_alphabet_observation_freeze.json')]
for reg in regs:
    for p,h in reg['bindings'].items(): assert sha(p)==h,p
for tag in ('LR038_independent_index_v1','LR038_commons_file_metadata_v1','LR038_alphabet_page_preview_v1'):check_guard(tag)
recs=[load('literature/raw/LR038/'+p) for p in ('metadata_request1.json','metadata_request2.json','image_request1.json')]
for r in recs:assert r['status']==200 and r['TLS_verification_enabled'] and r['TLS_verification_succeeded'] and r['no_retry'] and r['within_cap'] and sha(r['path'])==r['sha256']
assert [r['bytes'] for r in recs]==[381475,2783,710004]
idx=load('literature/raw/LR038/index_metadata_extraction.json');matches=[a for a in idx['selected_anchors'] if a['text'].strip()=='254'];assert len(matches)==1 and '.djvu/260' in matches[0]['attributes']['href']
meta=load(recs[1]['path']);file=list(meta['query']['pages'].values())[0];info=file['imageinfo'][0];sel=regs[1]
assert sel['selected_url']==info['thumburl']==recs[2]['requested_url'] and info['extmetadata']['LicenseShortName']['value']=='Public domain'
obs=load('data/metadata/LR038_original_alphabet_observations_v1.json');assert obs['source_sha256']==sha(obs['source_path']) and obs['whole_page_views']==1 and obs['crops_rotations_enhancements_OCR']==0
with Image.open(obs['source_path']) as im:assert list(im.size)==obs['source_size']==[1920,3100]
expected=list('abcdefghiklmnopqrstuxyz');assert obs['printed_labels_left_to_right']==expected
assert [g['label'] for g in obs['geometry_inventory_analytic_not_fitted_decoder']]==expected
assert obs['abbreviation_prose_visually_checked']['final_letters_named']==['m','n'] and obs['no_Munich_transfer_certified'] and obs['no_Voynich_mapping_or_meaning']
report='reports/LR038_ORIGINAL_HISTORICAL_ALPHABET_GRAPHIC_REPORT.md';t=Path(report).read_text(encoding='utf-8');summary=t.split('## New source findings (bounded)')[1].split('## Access, geometry and exposure')[0]
assert len(summary.split())<=regs[0]['source_summary_words'],len(summary.split())
assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
O=Path('results/LR038');assert not O.exists();O.mkdir()
dump(O/'readiness_predictions.json',dict(P1='PASS',P2='PASS',P3='PASS',supplied_original_printed_key=True,printed_correspondences=23,qualified_handwritten_classifier=False,source_transfer_not_yet_tested=True,no_Voynich_key=True))
dump(O/'exposure_ledger.json',dict(article_whole_page_views=1,selected_printed_page=254,scan_page=260,new_manuscript_pixels=0,new_Voynich_pixels=0,protected_corpus_parse=False,primed_observer=True,not_unseen_reading=True,unused_capacity_closed=True))
prior=prior_checks();dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),metadata_requests=2,image_requests=1,raw_bytes=sum(r['bytes'] for r in recs),actual_geometry=[1920,3100],provider_geometry_mismatch_retained=True,source_summary_words=len(summary.split()),direct_quotation_words=0))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,retention_not_independent_visual_validation=True))
extras=['literature/notes/LR038_independent_Omont_alphabet_graphic_scope.md']+[p.as_posix() for p in Path('literature/raw/LR038').rglob('*') if p.is_file()]+[p.as_posix() for p in Path('logs').glob('LR038*') if p.is_file()]
note='LR038 independently hosted original alphabet graphic:P1PASS/P2PASS/P3PASS; printed254→scan260 mapping/sourcePD metadata frozen before710,004-byte1920×3100preview.23labelled forms and below-word finalm/n abbreviation prose inspected; finegeometry/handwrittenvariation unknown, no Munich/Voynich transfer.2metadata/1image request/1wholeview/guardsPASS; unusedcapacity closed. Next supplied-key historical physical transfer pilot, prior failed/unknown results unchanged.'
print(dict(status='sealed',paths=seal('LR038',report,note,extras,'Independent original published alphabet graphic with frozen pagination/provenance and uncertainty')))
