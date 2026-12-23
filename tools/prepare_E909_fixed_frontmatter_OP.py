"""History and geometry identity only; no render, crop, body or image access."""
from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
a=read('results/E908/v1/independent_audit.json')
assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['PDF_metadata_agree']and not a['PDF_XML_counts_agree']
assert a['PDF']['page_count']==1092 and a['XML']['page_records']==1098 and a['prediction_pass']is False
raw='data/raw/asset_bytes/E907/0_entity.bin';h=sha(raw)
assert h=='a8bd8c50c6c9ad0ec610002ce98b9ca0c7a3b7dc1aaeb23d6286fe0ca4ecb6a5'
url='https://archive.org/download/americanmedicina00mill/americanmedicina00mill.pdf'
history='data/metadata/E909_PDF_first8_source_history.json'
p=subprocess.run([sys.executable,'-B','-X','utf8',str(local('tools/lookup_source_history.py')),
 '--url',url,'--sha256',h,'--pages','1','2','3','4','5','6','7','8','--output',history],cwd=R,capture_output=True,timeout=30)
assert p.returncode==0
v=subprocess.run(['rg','-l','--glob','*.md','americanmedicina00mill','reports'],cwd=R,capture_output=True,text=True,timeout=15)
assert v.returncode in [0,1];hits=v.stdout.splitlines();assert len(hits)<=30
write('data/metadata/E909_fixed_frontmatter_preparation.json',dict(utc=now(),registered=False,executed=False,
 PDF_source=raw,PDF_bytes=local(raw).stat().st_size,PDF_SHA256=h,source_lineage='derivative',URL=url,
 physical_PDF_pages=[1,2,3,4,5,6,7,8],window_proposed_before_E908_actual_metadata=True,
 origin_final='results/E908/v1/independent_audit.json',origin_final_SHA256=sha('results/E908/v1/independent_audit.json'),
 origin_seal='results/E908/report_artifact_manifest.json',origin_seal_SHA256=sha('results/E908/report_artifact_manifest.json'),
 PDF_geometry_from_independent_interpretations_agrees=True,
 pypdf_first8_metadata=a['PDF']['pages'][:8],Poppler_first8_metadata=a['reference_PDF']['pages'][:8],
 history_path=history,history_SHA256=sha(history),history_status=read(history)['status'],
 manual_literal_ID_completed_report_candidates=hits,
 prior_exposure='E905catalogue/E906itemmetadata/E907byte hashes/E908PDFgeometry and selected XML fields; no source pixel/body/text view.',
 manual_review='Known E905/E906/E907/E908 completed reports reviewed. Bounded lookup and exact-ID report search do not prove first use, pristine pages, copy or model independence.',
 E908_negative_count_inventory_unchanged=True,PDF_XML_alignment_gate_closed=True,
 XML_Title_index7_not_PDF_page_assignment=True,no_export_filter_or_offset_admitted=True,
 independent_PDF_only_visible_edition_question_not_aligned_control_qualification=True,
 no_PDF_XML_body_render_text_OCR_crop_image_model_native_or_holdout_access=True))
print('E909 exact first-eight physical PDF page history prepared; no source view/render.')
