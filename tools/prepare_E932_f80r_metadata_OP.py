from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_147.json')['closed_scopes']==231
rows=[x for x in read('results/E045/v1/acquisition.json')['images']if x['page']=='f80r'];assert len(rows)==1
r=rows[0];url='https://collections.library.yale.edu/iiif/2/1006218/full/full/0/default.jpg';expected='81223a0b0aa0a24fe821cf62a9bdf4ac504f222ab3cfcb89fcedd7946bceada0'
assert r['url']==url and r['sha256']==expected and r['path']=='data/images/E045/f80r_original.jpg'and r['bytes']==2458868 and r['dimensions']==[2793,3733]
history='data/metadata/E932_proposed_f80r_source_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=expected,PDF_pages=[]),history)
hits=[]
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  t=p.read_text(encoding='utf8').casefold()
  if any(x.casefold()in t for x in ['f80r',url,expected,'1006218']):hits.append(p.relative_to(R).as_posix())
reviewed=['reports/E045_COMPETING_TAIL_IMAGE_REPORT.md','reports/E329_NATIVE_METADATA_READINESS_REPORT.md','reports/E033_IMAGE_CASE_AUDIT_REPORT.md','reports/E661_REPEATED_WORD_CONTEXT_REPORT.md','reports/E670_RECIPROCAL_LOCAL_NEIGHBORHOOD_REPORT.md','reports/E722_RETAINED_FIRST_CANDIDATE_ROLE_REPORT.md','reports/E901_TECHNICAL_STOP_REPORT.md']
reviewed=[p for p in reviewed if local(p).is_file()]
inputs=['results/E045/v1/acquisition.json','data/metadata/E045_visual_exposure.json','data/metadata/E045_case_freeze.json','data/metadata/yale_canvases.json','data/metadata/folio_split.json','results/E329/v1/group_eligibility.json','results/E329/v1/summary.json','data/metadata/E847_reserved_group_public_exposure_notice_v1.json','data/metadata/E901_technical_stop_addendum.json']
write('data/metadata/E932_f80r_metadata_preparation.json',dict(utc=now(),registered=False,executed=False,fixed_page='f80r',fixed_group='f80',URL=url,known_source_SHA256=expected,declared_source_record=r,source_record_not_new_physical_foliation_truth=True,history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_page_URL_ID_hash_completed_candidates=hits,reviewed_completed_reports=reviewed,unreviewed_candidates_require_read_before_registration=sorted(set(hits+[x['path']for x in h['document_hits']])-set(reviewed)),proposed_metadata_inputs={p:sha(p)for p in inputs},current_raw_file_existence_hash_dimensions_not_checked=True,no_native_text_or_raw_image_bytes_decoded_viewed_or_hashed=True,old_E045_word_and_overview_exposure_disclosed=True,viewing_envelope_heuristic_not_certified_boundary=True,no_E329_fivefold_gate_relaxation_or_scope_rerun=True,no_download_LFSfetch_or_source_replacement=True,E847_unlocated_public_overlap_unknown=True,no_firstuse_pristine_or_independence_claim=True,no_experiment_registration_or_image_permission_from_preparation=True))
print('E932 exact old f80r source/history and metadata-only draft prepared; current image bytes not opened or verified.')
