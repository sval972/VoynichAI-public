from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
p=read('data/metadata/E936_layout_preparation.json');assert not p['unreviewed_candidates_require_read_before_registration']and not p['registered']and not p['executed']
s=(R/'experiments/E933_KNOWN_FRAME_LAYOUT_PROTOCOL.md').read_text('utf8').replace('E933','E936')
old="returned detailoriginal and data:image/png;base64 payload, strictcanonical"
assert s.count(old)==1;s=s.replace(old,"returned detailoriginal, exactrootimage_url+optionaldetailkeys only, and either\ndata:image/png;base64, or data:application/octet-stream;base64, payload, strictcanonical")
old='SHA256 as the retained pre-viewPNG BEFORE emitting it once with originaldetail.'
assert s.count(old)==1;s=s.replace(old,'''SHA256 as the retained pre-viewPNG BEFORE emitting it once with originaldetail.
Preserve declared MIME in receipt. If opaque, presentation changes ONLY the
data-URL MIME prefix to image/png AFTERidentitycheck, keeping base64 payload
characters and decoded bytes unchanged; record conversion and source/destination
MIME. This is not resampling, re-encoding, source modification or raw-labelrepair.
Unknown extra fields/candidates/wrapper/MIME fail closed before emission.''')
old='''JSbase64/SHA/PNGheader helper must pass independent Pythonknown-vector checks
and ONEownedfixture view_image return beforeactual. Ownedfixturecall emits no
image to the observer and doesnot consume the one REALsourceview. If exactPNG
return contract unavailable in qualification, stopbeforeactualsourcepixels.'''
assert s.count(old)==1;s=s.replace(old,'''JSbase64/SHA/PNGheader helper must pass independent Pythonknown-vector checks
through32MiBdomaincap, ownedpositive-negative/refusal tests and a full matched
representation check on the ALREADYRETAINED E934ownedreturn independently
audited by E935. Zero NEWownedfixture toolcalls; do not repeat E934/E933.
The newfixedopaque-or-PNG rule is explicit BEFOREnativeoutcome, qualified in
Node and actualV8onretainedOWNEDdata before sourcepixels. No nativecriterion
relaxation or fallback. If qualification fails, stopbefore sourcepixels.''')
s=s.replace('preserveoldv11','preserveoldv11/v12')
s+='''
## New scope and unchanged earlier outcomes

E933 CLOSEDpre-source technicalnonpass, lostownedreturnUNKNOWN/alloriginal
actualsourcecase/codefreeze/permit/pixels/view/observations/finalABSENTFOREVER.
E934fullnewownedreturnretained, rootimage_url/detailoriginal/opaqueMIME, original
PNG-onlyNone unchanged. E935separateofflineaudit exact107B11x7ownedPNGonly,
zero newtoolcalls/images/nativeinputs. Those results motivate this NEWprotocol,
not a retrospective diagnosis of E933 or permission inherited from E935.
OriginalE933source-preparation/observation code was UNQUALIFIED/UNEXECUTED;
newcopiedimplementation must pass full meaningfulqualifications before actual.
Full preceding state/closed scopes remain authoritative; no recovery of stopped
sources, hidden native pixelview, fold redefinition or pristine-source claim.
'''
dest='experiments/E936_KNOWN_FRAME_LAYOUT_PROTOCOL.md';(R/dest).open('x',encoding='utf8').write(s)
review=['reports/E045_COMPETING_TAIL_IMAGE_REPORT.md','reports/E329_NATIVE_METADATA_READINESS_REPORT.md','reports/E722_RETAINED_FIRST_CANDIDATE_ROLE_REPORT.md','reports/E932_F80R_ENCODED_SOURCE_METADATA_REPORT.md','reports/E933_PRE_SOURCE_IMAGE_RETURN_GATE_STOP_REPORT.md','reports/E934_OWNED_RETURN_REPRESENTATION_REPORT.md','reports/E935_RETAINED_OPAQUE_OWNED_PAYLOAD_REPORT.md']
write('data/metadata/E936_manual_review_completion.json',dict(utc=now(),reviewed_reports={p:sha(p)for p in review},all_history_candidates_accounted_for=True,history_miss_not_firstuse_or_pristine=True,known_repeated_primed_TRAIN_extent=True,E045_word_context_and_overview_exposure_preserved=True,E329_original_FAIL_no_relaxation=True,E722_f88r_separate_not_f80r_geometry_truth=True,E932_only_nominal_encoded_integrity=True,E933_original_absences_and_unknown_return_preserved=True,E934_original_refusal_preserved=True,E935_small_owned_payload_only=True,source_decode_crop_view_performed=False))
print('E936 proposal and manual review completed only; source not decoded or viewed.')
