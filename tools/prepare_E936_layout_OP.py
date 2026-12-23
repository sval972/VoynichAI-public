from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_151.json')['closed_scopes']==235
a=read('results/E935/v1/independent_audit.json');assert a['prediction_pass']is True and a['new_tool_calls']==a['observer_image_emissions']==0
url='https://collections.library.yale.edu/iiif/2/1006218/full/full/0/default.jpg';digest='81223a0b0aa0a24fe821cf62a9bdf4ac504f222ab3cfcb89fcedd7946bceada0';history='data/metadata/E936_proposed_f80r_layout_history.json'
h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=digest,PDF_pages=[]),history)
hits=[]
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  text=p.read_text('utf8').casefold()
  if any(x.casefold()in text for x in ['f80r',url,digest,'1006218']):hits.append(p.relative_to(R).as_posix())
prior=read('data/metadata/E933_layout_preparation.json')
reviewed=list(dict.fromkeys(prior['reviewed_completed_reports']+['reports/E933_PRE_SOURCE_IMAGE_RETURN_GATE_STOP_REPORT.md','reports/E934_OWNED_RETURN_REPRESENTATION_REPORT.md','reports/E935_RETAINED_OPAQUE_OWNED_PAYLOAD_REPORT.md']))
write('data/metadata/E936_layout_preparation.json',dict(utc=now(),registered=False,executed=False,page='f80r',nominal_group='f80',URL=url,known_source_SHA256=digest,source_path='data/images/E045/f80r_original.jpg',old_fixed_envelope=[224,150,2569,3583],proposed_crop_dimensions=[2345,3433],history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_page_URL_ID_hash_report_candidates=hits,reviewed_completed_reports=reviewed,unreviewed_candidates_require_read_before_registration=sorted(set(hits+[x['path']for x in h['document_hits']])-set(reviewed)),basis_report_hashes={p:sha(p)for p in reviewed},E933_original_source_stages_ABSENT=True,E934_original_PNG_only_None=True,E935_new_owned_opaque_payload_identity_only=True,old_envelope_heuristic_not_boundary_truth=True,known_primed_development_not_fresh_confirmation=True,fullframe_machine_decode_requires_honest_disclosure=True,only_old_rectangle_proposed_for_view=True,no_source_decode_crop_view=True,no_corpus_model_or_newnetwork=True,holdout_E329_failed_gate_preserved=True,E847_unlocated_overlap_UNKNOWN=True,index_miss_not_firstuse_pristine_or_independence=True))
print('E936 history/manual-candidate preparation only; no native source opened or viewed.')
