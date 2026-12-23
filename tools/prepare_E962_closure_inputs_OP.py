from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
from tools.E962_ledger_assembly import assemble
from tools.E962_claims_A import check as A
from tools.E962_claims_B import check as B
io.guard('OP_E962_reading_return_v1');a=io.read(io.BASE+'/window_audit.json');p=a['metadata']['projection'];assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None and p['source_status']=='TRANSPORT_ERROR'and p['window_scalars']==0
d=dict(assessable=False,claims=[],observations=['The common original projection contains a transport-error receipt and zero source-window scalars. No source page content was returned.'],inferences=[],unknowns=['The proposed page identity, availability, owner, date, control context, operative rules and key/transcription/answer pointers are unassessed. A timeout does not prove a server status, resource absence or network cause.'],public_native_text_example_observed=False)
frames={r['role']:io.read(r['result'])['result']for r in a['actors']};l=assemble(d,frames,io.sha(io.BASE+'/reading/return.json'));x,y=A(l,frames),B(l,frames);assert x==y and x['secondary_pointer_prediction_pass']is None and x['global_literal_words']==0
io.write('data/metadata/E962_human_decisions.json',d)
io.write('data/metadata/E962_closure_plan.json',dict(utc=io.now(),P0=x['P0'],P1=x['P1'],prediction_pass=None,primary_identity_prediction_pass=None,latest_state_text='## Latest E962 — proposed Borg page unassessed after one reported timeout\n\nP0PASS/UNASSESSED_POINTER_CONTEXT/None; primary identity alsoNone. One exact\nverified-TLS no-redirect HTTPSGET reportedURLError-timeout/statusNone; no headers,\ncomplete entity or partial entity returned. Two window and two claim actors0-ended;\none metadata-only common original projection COMPLETE, zero source scalars/quotes.\nNot server-status/workabsence/physical-wire proof, no retry/client/URL rescue.\nreports/E962_BORG_SOURCE_READINESS_REPORT.md. No Borg control artifacts admitted;\nknown-control role remains DEVELOPMENT, no native/holdout access.',next_state_text='## Immediate next\n\nChoose a genuinely distinct registered question from completed evidence. The\nE962 proposed Borg source route is closed without retry/alternate client/URL.\nDo not rescue earlier locator, paragraph, physical-ink or key branches. Prefer\nan informative source-free falsification or a prospectively justified primary\nsource question with exact history and explicit exposure/uncertainty roles.\nContinue authorized allowance goal towardabout1%, preserving finish/commit reserve.'))
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');source=io.read(io.BASE+'/raw/packet.json');intent=io.read(io.BASE+'/reading/intent.json')
text=f'''# E962 — Proposed Borg project page: source readiness unassessed

21 October2026. Completed registered scope; no decipherment or native key claim.

## Plain-language explanation

**Question.** Could one proposed Borg project page identify this published cipher
control and explicitly point to its key, transcription and answer?

**Approach.** We registered one exact HTTPS request before implementation, tested
the request recorder with owned response stubs, and used separate programs to
check the same returned bytes and pointer claims. No linked files were requested.

**Findings.** The request reported a timeout. It returned no HTTP status, headers
or body. Consequently both the page identity and the three-pointer requirement
are unassessed. This supplies no Borg control data and no evidence for a Voynich
reading. The process completed correctly enough to preserve this limited result.

**Limitations.** A timeout does not show that the work or page is absent. We did
not trace the physical network, DNS, proxy or TLS backend. Owned stubs test our
code's behavior; they do not verify the remote transport or authenticate a work.
Two programs and one human annotation are not independent documentary witnesses.

**Next step.** Close this request route without a retry or alternate client/URL.
Select a distinct question supported by completed research, rather than treating
missing source content as a reason to relax the gate or extend the search.

## Registered contracts and actual result

Protocol: experiments/E962_BORG_PRIMARY_PAGE_PROTOCOL.md. Proposed literal route
https://cl.lingfil.uu.se/~bea/borg/ came from general knowledge, not a link verified
in reviewed reports. Bounded exact-source history was UNKNOWN; manual completed
report review established only the existing published-control context. No claim
of first use, pristine exposure, source independence, authenticated owner or date.
LR012's likely-Latin cue is author-reported known-control information, not a
Voynich language prior. Copiale's mature partial known-key controls were not rerun.

ONE logical ordinary GET was made at {source['started_utc']} through
{source['finished_utc']}, with verified TLS configured, no redirect handling that
follows locations, no retries, credentials, cookies, account or linked requests.
The source worker returned a complete receipt: TRANSPORT_ERROR, URLError,
reported message describing a timeout; status and response URL are null. This
does not identify the failing network layer or establish a remote server status.
The logical call counter is not a physical-wire or packet counter.

Raw actual directory contains only packet.json. headers.bin, entity.bin and
partial_entity.bin are ABSENT; their count/checksum fields are null. There is no
complete entity checksum, HTTP body checksum or source-window text. The empty
window UTF8 hash is a projection checksum, not a fetched-source checksum.
No origin HTML byte, page, asset, image, PDF, OCR, dataset, model, protected text
or native corpus entered this scope. Source-window and tail scalar counts do not
imply that an absent entity was decoded. Full-entity/tail fields remain null.

Primary identity prediction: UNASSESSED/None. Source-window provenance P0 PASS,
P1 NOT_READY_SOURCE. Secondary pointer prediction: UNASSESSED/None, P0 PASS,
P1 UNASSESSED_POINTER_CONTEXT. The original secondary final is created by fresh
claim actors during closure; no claimed key/transcription/answer pointer exists.
No False prediction for resource absence and no control or benchmark admission.

## Original reading, annotation and exposures

ONE original common ASCII metadata projection, {intent['projection_scalars']} scalars,
was completely displayed once and recorded COMPLETE_WINDOW. It contains zero
source-window scalars. No A/B body reprint, expansion, rendering, click or tail
reading occurred. The human annotation records uncertainty, contains no literal
claims and quotes zero words across both roles. One annotation is cloned into
two program-role records; programs validate schemas/spans/gates, not semantics.
Public-native observation flag False means none was observed in this empty
source return; it is not a claim about the unavailable page's content. Any future
Borg control remains entire-work DEVELOPMENT/potentially pretrained, never fresh
native anchors or blind test. All native splits/exclusions/exposure logs unchanged.
The21October keyword-search exposure addendum remains authoritative; no older
raw note, source tail or unknown search extent was reconstructed here.

## Scientific correctness and process evidence

Successful version2 qualification: {len(q['header_cases'])} separate header cases,
{len(q['source_cases'])} source-stub cases, {len(q['scan_cases'])} raw Unicode/cutoff/literal
cases, {len(q['malformed_packets'])} malformed packets, {len(q['claim_cases'])} claim verdict
cases, {len(q['invalid_claims'])} corrupt claim ledgers, {len(q['attribute_cases'])} attribute
syntax cases. Explicit expected outcomes accompany scanner cases; no normalization
or HTML entity decoding. Odd25 total quoted words accepted,26 refused; ambiguous
occurrences require explicit spans. Current/other/general/unresolved roles and
confidence/quarantine/unassessed states remain distinct. Syntax does not certify
visible context, historical identity or target contents.

Five fresh complete source-window/claim flows cover positive, negative,
unassessable identity, transport and decode refusal. A malformed packet also
completes a contract-refusal final write/reread. Standalone worker success,
four strictJSON/duplicate-key or nonfinite refusals, duplicate final key refusal,
and12 real failed/missing/deadline controls cover both actor positions in both
phases. All controlled children ended. The exact pre-existing-config acquisition,
window and claim closure entries passed {len(o['cases'])} outer controls, including
missing config, duplicate output and real failure/missing/deadline outcomes.
Synthetic reading records are explicitly owned surrogates, not human readings.

First qualification version1 failed because the test harness supplied a Python
str to a byte decoder during strictJSON tests. The original AttributeError log,
guard and all preceding owned fixtures remain unchanged. Version2 corrects the
input type and uses its own qualification/v2 directory; no failed qualification
fixture was overwritten, and no original source attempt had occurred. Guard/
manifest revisions were made before v2 qualification, freeze and source access.
The initial code-preparation snapshot is historical; the release freeze binds
the actual later code. Header terminal blank lines were retained via a narrow
hash-bound owned-stub spacing note; no source bytes or LFS attributes changed.

Actual acquisition worker, primary controller and both window actors ended0;
fresh claim controller and both claim actors must end0 before closure seals.
The committed freeze, exclusive launch permit and request intent preceded the
request, dispatched through OP007. Three static configs were created once at
freeze; runtime claim config is created only after original reading. Request
worker20s/controller60s bounds remain fixed; no Azure, installation or GPU.
All files are projectlocal, scope cap32MiB including archives/seal reserve.

## Interpretation and preservation

This is a complete documented source-readiness nonpass, not an original P0partial
or a failed Borg decipherment. The historical source, language, complete key and
paired control alignment remain unverified. Structural fit is not translation;
no Voynich language/cipher family/key/sound/meaning or decipherment is established.
All earlier closed scopes, frozen negatives,19originalpartials and conditional
missing paths remain preserved. E962 advances process auditability only; it adds
no decipherment evidence. No push, publication, contact, provisioning or reset.
'''
io.local('data/metadata/E962_report_draft.md').open('xb').write(text.encode('utf8'));io.write('data/metadata/E962_closure_preflight.json',dict(utc=io.now(),human_claims_preflight_A_B_agree=True,secondary_prediction=None,quote_words=0,primary=None,actual_claim_actors_not_yet_executed=True,scope_closed_without_source_retry=True));print('E962 zero-quote unassessed annotation and plain-language closure draft prepared after original reading.')
