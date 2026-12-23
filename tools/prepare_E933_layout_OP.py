from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_148.json')['closed_scopes']==232
a=read('results/E932/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and a['analysis']['layout_view']=='NOT_AUTHORIZED'and a['analysis']['leaf_boundary']=='NOT_VERIFIED'
url='https://collections.library.yale.edu/iiif/2/1006218/full/full/0/default.jpg';digest='81223a0b0aa0a24fe821cf62a9bdf4ac504f222ab3cfcb89fcedd7946bceada0';history='data/metadata/E933_proposed_f80r_layout_history.json'
h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=digest,PDF_pages=[]),history)
hits=[]
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  text=p.read_text(encoding='utf8').casefold()
  if any(x.casefold()in text for x in ['f80r',url,digest,'1006218']):hits.append(p.relative_to(R).as_posix())
reviewed=['reports/E045_COMPETING_TAIL_IMAGE_REPORT.md','reports/E329_NATIVE_METADATA_READINESS_REPORT.md','reports/E931_PROPOSED_CATALOGUE_LOCATOR_NEGATIVE_REPORT.md','reports/E932_F80R_ENCODED_SOURCE_METADATA_REPORT.md','reports/E901_RECORDED_METADATA_TECHNICAL_STOP_REPORT.md','reports/E722_RETAINED_FIRST_CANDIDATE_ROLE_REPORT.md','reports/E912_JOINING_UNCERTAINTY_REPORT.md','reports/E930_CONTINUITY_JOIN_CREATION_REPORT.md']
write('data/metadata/E933_layout_preparation.json',dict(utc=now(),registered=False,executed=False,page='f80r',nominal_group='f80',URL=url,known_source_SHA256=digest,source_path='data/images/E045/f80r_original.jpg',old_fixed_envelope=[224,150,2569,3583],proposed_crop_dimensions=[2345,3433],history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_page_URL_ID_hash_report_candidates=hits,reviewed_completed_reports=reviewed,unreviewed_candidates_require_read_before_registration=sorted(set(hits+[x['path']for x in h['document_hits']])-set(reviewed)),basis_report_hashes={p:sha(p)for p in reviewed},source_final_SHA256=sha('results/E932/v1/independent_audit.json'),source_seal_SHA256=sha('results/E932/report_artifact_manifest.json'),E932PASS_not_view_permission=True,old_envelope_heuristic_not_physical_border_truth=True,known_development_repeated_extent_not_fresh_confirmation=True,proposed_fullframe_machine_decode_must_be_disclosed=True,only_bounded_old_rectangle_may_be_proposed_for_human_view=True,no_pixeldecode_crop_or_view_performed=True,no_corpus_transcription_model_or_newnetwork=True,holdout_exclusions_and_E329_failed_fivefold_preserved=True,E847_unlocated_overlap_UNKNOWN=True,miss_not_firstuse_pristine_or_independence=True))
print('E933 one-old-extent layout observation draft/history prepared only; no image decode or view.')
