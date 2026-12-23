from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
notice='data/metadata/E951_frozen_heading_anchor_notice.json';n=read(notice);a=read('results/E951/v1/independent_audit.json')
assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is False
assert all(v['identity']['features']['prediction_pass']is True and v['outline']['prediction_pass']is False for v in a['metadata']['extractor_versions'])
assert sha(n['source_path'])==n['source_SHA256']=='edb32371e7eb8d16d001a50ecdc788d468b337c1d342959532f4f70c0f7f556b'
roles=[]
for row in n['anchors']:
 role=row['role'];page=row['page_text'];lo,hi=row['possible_future_linear_interval'];assert sha(page['path'])==page['sha256']and row['physical_PDF_page']==3
 roles.append(dict(role=role,source_path=page['path'],source_SHA256=page['sha256'],source_page_text_scalars=page['scalars'],start_after_heading=lo,end_before_next_heading=hi,selected_section_scalars=hi-lo,next_section_boundary=dict(PDF_page=3,Roman='V',start=hi),prior_fullpage_machine_processed_and_DEVELOPMENT_quarantined=True))
assert [(v['role'],v['start_after_heading'],v['end_before_next_heading'],v['selected_section_scalars'])for v in roles]==[('A',3091,3666,575),('B',3112,3697,585)]
review=['reports/E951_GRPOLY_IDENTITY_OUTLINE_NEGATIVE_REPORT.md','reports/E951_LOCAL_RAW_RETENTION_ADDENDUM.md','reports/E950_GRPOLY_PRIMARY_LOCATOR_REPORT.md','reports/E949_TRAIN_MASK_LOCATOR_NEGATIVE_REPORT.md','reports/E945_INTRO_REFERENCE_READINESS_CLOSED_REPORT.md','reports/E948_EXACT_COMPONENT_INTERVAL_REPORT.md']
write('data/metadata/E952_source_preparation.json',dict(utc=now(),registered=False,executed=False,URL='https://users.iit.demokritos.gr/~bgat/ICDAR2015_gatos.pdf',PDF_source_path=n['source_path'],PDF_source_SHA256=n['source_SHA256'],history_path='data/metadata/E952_page3_retained_source_history.json',history_SHA256=sha('data/metadata/E952_page3_retained_source_history.json'),history_status=read('data/metadata/E952_page3_retained_source_history.json')['status'],role_sources=roles,reviewed_report_hashes={p:sha(p)for p in review},anchor_notice=notice,anchor_notice_SHA256=sha(notice),manual_prior_scope='E950 searchfirst8000/6606tailCLOSED; E951wholePDF/all5pagetextmachineprocessed, originalprefixes/headingsread plus ancillary Bprefixrepeat; page3body not addressed by reviewed human reading commands, not pristine.',E951_combined_False_and_partial_heading_parser_unchanged=True,source_not_clone_available=True,local_raw_retention_notice='data/metadata/E951_ignored_raw_source_retention_notice.json',exposure_repeat_notice='data/metadata/E951_ancillary_prefix_repeat_notice.json',no_new_network_or_source_body_read=True,no_native_GT_TRAIN_or_data_admission=True))
print('E952 exact source history/prior exposures/575-and585-scalar bounds recorded from sealed metadata; no interval body read.')
