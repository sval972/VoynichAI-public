"""Prepare local metadata-only scope from completed byte admission, no format parse."""
from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
a=read('results/E907/v1/independent_audit.json');assert a['P1']=='BOTH_ASSET_BYTES_VERIFIED'and a['prediction_pass']is True
plan=read('data/metadata/E907_preregistration.json')['assets'];records=[]
for j,kind in enumerate(['PDF','XML']):
 raw='data/raw/asset_bytes/E907/'+str(j)+'_entity.bin';h=sha(raw)
 assert h==a['metadata']['records'][j]['raw']['sha256']
 out='data/metadata/E908_'+kind+'_source_history.json'
 p=subprocess.run([sys.executable,'-B','-X','utf8',str(local('tools/lookup_source_history.py')),
  '--url',plan[j]['URL'],'--sha256',h,'--output',out],cwd=R,capture_output=True,timeout=30)
 assert p.returncode==0
 records.append(dict(kind=kind,raw_path=raw,SHA256=h,bytes=local(raw).stat().st_size,
  source_lineage=plan[j]['descriptor']['source'],URL=plan[j]['URL'],history_path=out,
  history_SHA256=sha(out),history_status=read(out)['status']))
paths=['reports/E851_BOTANICAL_PDF_XML_METADATA_REPORT.md',
 'reports/E852_BOTANICAL_FRONTMATTER_PHYSICAL_REVIEW_REPORT.md',
 'reports/E906_SELECTED_ITEM_METADATA_REPORT.md','reports/E907_EXACT_DERIVATIVE_ASSET_BYTES_REPORT.md']
write('data/metadata/E908_local_structure_preparation.json',dict(utc=now(),registered=False,executed=False,
 assets=records,origin_final='results/E907/v1/independent_audit.json',origin_final_SHA256=sha('results/E907/v1/independent_audit.json'),
 origin_seal='results/E907/report_artifact_manifest.json',origin_seal_SHA256=sha('results/E907/report_artifact_manifest.json'),
 reviewed_report_bindings={p:sha(p)for p in paths},
 prior_same_item_exposure='E905catalogue/E906itemmetadata/E907raw byte hashing only; no PDF/XML format parse or content view.',
 manual_history='Bounded exact-ID completed-report search and known E905/E906/E907 reports reviewed; no first-use, pristine or independence claim from index misses. Known raw versions and separate provider lineage retained.',
 closed_scopes='E905query/E906original-PDF-selection and original reading/E907byte retrieval closed; no rerender/retry/substitution. Old E851/E852Curtis source bodies/views closed; reports only inform method/uncertainty.',
 no_PDF_XML_format_parse_or_body_image_read=True,no_pages_proposed_for_metadata_only_stage=True,
 metadata_assertion_imagecount='1096',physical_pdf_count_and_XML_alignment_unknown=True))
print('E908 exact local byte identities/history prepared; no PDF/XML format parse.')
