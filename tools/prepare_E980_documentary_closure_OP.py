from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E980_io as io
from tools.E980_notes_A import check as A
from tools.E980_notes_B import check as B
io.guard('OP_E980_reading_return_v1');a=io.read(io.BASE+'/independent_audit.json');p=a['projection'];d=p['document'];text=d['UTF8_document'];assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and d['decoded_SHA256']=='cf719604e61ad2e58811372e41b7a095237b593c9625a1d440809ef67e615808'and d['decoded_bytes']==4860 and d['document_scalars']==4856
claims=[]
for field,literal,meaning in [('ARCHIVE_ROLE','"data" folder','The README attributes the full gibberish dataset to this folder; it does not specify an exact filename-to-metadata-row mapping.'),('PRODUCER_ROLE','full metadata','The repository explicitly says it cannot provide full participant metadata because of identifiability; this does not establish the individual-producer linkage we would need for an independent identity claim.'),('PRODUCER_ROLE','scans of their full','The source says full handwritten-document scans are not provided for privacy. No physical transcription verification follows, nor absence of scans everywhere.'),('ARCHIVE_ROLE','anonymized','The provided material is described as anonymized Unicode transcriptions used in the paper, not complete identified originals.'),('LICENSE','modified MIT license','The README states a modified MIT licence for its code and gibberish datasets unless otherwise indicated, explicitly excluding other text datasets. This is a source assertion, not legal certification of every object.')]:
 lo=text.index(literal);claims.append(dict(field=field,literal=literal,start=lo,end=lo+len(literal),interpretation=meaning,confidence='HIGH'))
notes=dict(source_SHA256=d['decoded_SHA256'],claims=claims,observations=['The complete pinned document describes repository data/result folder roles and anonymous transcription availability.','The document states that full participant metadata and full handwritten scans are withheld because they may identify people.','No explicit specialist/group code definitions or exact sample-ID-to-filename rule is provided in this document.'],inferences=['Literal archive-name correspondence can be tested prospectively as a string relation, but it must not become verified producer identity.','A source-reported anonymous human task may be an attributed DEVELOPMENT comparator; this document does not prove semantic absence or supply physical transcription ground truth.'],unknowns=['The precise group/specialist code definitions, transcription conventions and individual producer linkage including experimenter reuse remain unresolved.','Per-file licence exceptions, prompt adherence, copying and physical-original correspondence remain unverified.'],public_native_example_or_membership_unclear=False,role_definitions_supported=False,archive_manifest_mapping_supported=False,producer_independence_supported=False)
note=A(text,notes);assert note==B(text,notes);io.write('data/metadata/E980_human_documentary_notes.json',notes)
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');i=io.read(io.BASE+'/reading/intent.json')
report=f'''# E980 — Anonymous transcription role documented; producer linkage unresolved

21October2026 America/Chicago; source/closure22OctoberUTC.
P0PASS_SCOPED_PROVENANCE/P1PINNED_UTF8_DOCUMENT_READY_ONLY/technicalTrue.
280closed/23originalpartials. All three manual role-support questionsFalse
within this object; they are not paper-wide or dataset-family refutations.

## Plain-language explanation

**Question.** Does the pinned first-party README explain the metadata fields,
archive names and writer relationships before we use the candidate controls?

**Approach.** Retrieve one immutable object, independently verify/decode its bytes,
read one full common frame, then record attributed observations with exact spans.

**Findings.** The README describes the provided material as anonymized Unicode
transcriptions from the study and locates the gibberish data in its data folder.
It states that full participant metadata and handwritten scans cannot be provided
because of identifiability. It does not define the specialist/group codes, an
exact metadata-to-filename rule or individual producer linkage. Those questions
remain unsupported here. Its licence statement distinguishes the gibberish/code
material from other text datasets and retains an exceptions condition.

**Limitations.** This is one source and one observer, with mechanical checks of
content identity and quotation positions. It does not verify every author's
claim, individual writers, transcription accuracy, prompt adherence, semantic
absence, all-file rights or physical originals. No source-reported statistical
claim in the abstract was recomputed. No native or participant passage was read.

**Next step.** Freeze a central-directory-only audit of the separately pinned
candidate transcription ZIP and literal name correspondence to E979metadata.
Preserve unknowns and unmatched members. A matching filename is not writer
identity. Do not seek withheld identifying metadata/scans or open the manuscript
archive. Later use would remain an attributed DEVELOPMENT control.

## Exact raw identity and original reading

One ordinary verifiedTLS/no-followGET at the frozen GitblobAPI URL. Clientreports
200/JSON/declaredUTF8; rawJSON6983bytes/SHA256
16bb039463fefbc90b2a727a754cc235625225aa05a4c30d619083be5250cc71 .
No partial entity. The rawJSON retains all108ASCII base64 whitespace characters.
DecodedREADME4860bytes/4856Unicode scalars, SHA256
cf719604e61ad2e58811372e41b7a095237b593c9625a1d440809ef67e615808 ;
Gitblob47a42eed602fa6dbbed18c9018a4f53059fdb3e0 independentlyverified against
exact type/length/NUL-prefixed bytes. Header metadata is not wire octets;
network/proxy/cache behavior not traced. No Gitcommit/date/authorship inference.

Source line endings32CRLF/51bareLF/0bareCR, no BOM; unchanged. Mixed endings are
not silently normalized or interpreted as physical layout. ONE original common
ASCIIprojection{i['projection_scalars']}scalars fully read once, COMPLETE_WINDOW,
no reprint/extra context/linkfollow/Markdown execution. RawJSON/decoded whole
document machine-read, not pristine or independent documentary witnesses.
No literal native specimen was observed in this document; this is not a purity
certificate for the whole repository or a reversal of E976quarantine.

## Separate documentary assessment and correctness

Manual source-support flags: field/group definitionsFalse; exact archive/sample/
metadata mappingFalse; independently established producer linkageFalse.
False means this fullREADME does not supply that support, not the nonexistence
of such information elsewhere or a rejection of the human-production study.
Five attributed claims/{note['quoted_words']}quotedwords in one annotation;
two independent literal/schema validators agree. One observer is not two readers,
and quote agreement does not certify interpretation or create semantic truth.
Positive broad folder/transcription observations do not imply exact name rules.

{len(q['cases'])}owned header/blob/base64/document/source checks,
{len(q['documentary_note_qualification']['cases'])}owned note cases, nine malformed
packets, four fresh fullflows, six both-position real failure/missing/deadline
controls, standalone/strictJSON/duplicatefinal/{len(o['cases'])}exact outer cases
and the selected file/built-in runtime qualification passed before source.
Actual request/two frame actors/controllers/outers ended0 with config/PIDparents/
rawstdio/source-before-after/frozenhash/terminal/strict-reread checks. Programs
share JSON/hash/OS/runtime/formalization; no outside scholarly review claimed.
Preparationguardv2is an inherited working convention, no failedv1 fabricated.

All23originalpartial absences includingE976/E978preserved; E901/E933separate
complete nonpasses. Oldpaper tails/sourcebudgets/closedgrids/native47TRAIN28VAL
26FINAL/exclusions/splits/exposure logs/closedholdouts/raw/checksums/witnesses/
uncertainty/frozennegatives/LFS/map remain. Entire work DEVELOPMENT/potentially
pretrained, not blind confirmation. No participant/native archive, metricvalues,
images/code or feature/statistical/calibration/training operation. All artifacts
local/localCPU; no install/push/publish/contact/cloud/provision/reset. Latest96%
remaining/usertargetabout1%/finishreserve. No language/key/meaning/decipherment.
'''
io.local('data/metadata/E980_report_draft.md').open('xb').write(report.encode())
io.write('data/metadata/E980_closure_plan.json',dict(P0=a['P0'],P1=a['P1'],prediction_pass=True,latest_state_text='''## Latest E980 — anonymous transcription documentation, role gaps retained

P0PASS/PINNED_UTF8_DOCUMENT_READY_ONLY/technicalTrue. OneGET/JSON6983B, decoded
README4860B/4856scalars/Gitblob47a42eed602fa6dbbed18c9018a4f53059fdb3e0 verified;
one fullreadingCOMPLETE.32CRLF/51bareLF preserved. Source states anonymousUnicode
transcriptions provided; full participant metadata/scans withheld for privacy.
Field/group definitions, exact filename mapping and independent producer linkage
manualsupportFalse withinREADME. Fiveclaims/12quotedwords/two literalvalidators,
one observer/not independent truth. No participant/native text or metrics read.
reports/E980_PINNED_README_ROLE_REPORT.md and note/exposure audits authoritative.
''',next_state_text='''## Active resumed research and next evidence question

Latest usertargetabout1%remaining/replenished window, finish/checkpoint/localcommit
reserve. Intervening10%goal-tool objective stale; no agentreset. Lastobserved96%.

Next: register pinned candidate human-transcriptionZIP central-directory-only
audit and prospective literal basename correspondence to E979metadata. This is
a testable string relation, not assumed producer identity or a documented name
rule. Preserve unmatchedmembers/NA/group ambiguity/anonymous-original limits.
No memberpayload decompression, manuscriptZIP, publishedmetrics, withheldPII/scans,
native feature/statistics/holdout role change, oldpartial backfill or paper/tail/
client/closed-grid rescue. E981notyetregistered; all earlier closures preserved.
'''))
print('E980 attributed documentation closure prepared; exact source/notes verified, all three stronger role questions unsupported here.')
