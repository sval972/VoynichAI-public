"""Source-informed new hypothesis from an unselected locator, no sourcepixels."""
from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
a=read('results/E910/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P2']=='COMPLETE_WINDOW'and a['prediction_pass']is False
inv=a['inventory'];assert inv['selected_pair']is None and inv['selected_locator']['record_page']==11 and inv['selected_locator']['claim']['target_literal']=='appendix'
matches=[c for c in inv['locator_claims']if c['eligible']and c['record_page']==23 and c['claim']['literal_index']==3 and c['claim']['target_literal']=='plate 1']
assert len(matches)==1
loc=matches[0];assert loc['source_literal']['text']=='[To precede plate 1.]'
raw='data/raw/asset_bytes/E907/0_entity.bin';h=sha(raw);assert h=='a8bd8c50c6c9ad0ec610002ce98b9ca0c7a3b7dc1aaeb23d6286fe0ca4ecb6a5'
url='https://archive.org/download/americanmedicina00mill/americanmedicina00mill.pdf';pages=list(range(25,33))
history='data/metadata/E911_PDF_25_32_source_history.json'
p=subprocess.run([sys.executable,'-B','-X','utf8',str(local('tools/lookup_source_history.py')),'--url',url,'--sha256',h,'--pages']+[str(n)for n in pages]+['--output',history],cwd=R,capture_output=True,timeout=30)
assert p.returncode==0
v=subprocess.run(['rg','-l','--glob','*.md','americanmedicina00mill','reports'],cwd=R,capture_output=True,text=True,timeout=15);assert v.returncode in [0,1]
hits=v.stdout.splitlines();assert len(hits)<=30
g=read('results/E908/v1/independent_audit.json');assert g['PDF_metadata_agree']and not g['PDF_XML_counts_agree']
write('data/metadata/E911_plate1_followup_preparation.json',dict(utc=now(),registered=False,executed=False,
 source_path=raw,source_bytes=local(raw).stat().st_size,source_SHA256=h,source_lineage='derivative',URL=url,
 fixed_physical_PDF_pages=pages,source_final='results/E910/v1/independent_audit.json',source_final_SHA256=sha('results/E910/v1/independent_audit.json'),
 source_seal='results/E910/report_artifact_manifest.json',source_seal_SHA256=sha('results/E910/report_artifact_manifest.json'),
 original_selected_locator_preserved=inv['selected_locator'],proposed_unselected_locator=loc,
 new_scope_uses_later_unselected_locator_not_original_first_candidate=True,
 planning_is_adaptive_source_informed_not_independent_fresh_discovery=True,
 reason='The later literal is an explicit local placement instruction naming plate1, more precise for a new prospective figure test than the original broad appendix selection. Preserve original E910first selection and negative prediction; do not replace either.',
 history_path=history,history_SHA256=sha(history),history_status=read(history)['status'],
 manual_known_ID_completed_report_candidates=hits,manual_review='Known E905–E910completed reports reviewed. Bounded index/manual report misses do not prove first use, pristine pages, copying or model independence.',
 geometry_final='results/E908/v1/independent_audit.json',geometry_final_SHA256=sha('results/E908/v1/independent_audit.json'),
 pypdf_geometry=g['PDF']['pages'][24:32],Poppler_geometry=g['reference_PDF']['pages'][24:32],
 prior_exposure='E909physical1–8/E910physical9–24; new25–32pixels/body unviewed. Sourceindices/names/metadata already development/discovery-exposed.',
 closed_scopes='All originalviews through24 closed; no rerender/zoom/offset/synonym/date/locatorselection repair. E908count failure/E909date limit unchanged.',
 no_source_render_view_OCR_text_crop_model_threshold_native_or_holdout=True,
 no_specific_species_or_physical_page25_plate_assignment_assumed=True))
print('E911 exact25–32history/newsource-informed plate1hypothesis prepared; no sourcepixels.')
