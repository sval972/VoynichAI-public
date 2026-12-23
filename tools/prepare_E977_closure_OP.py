from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E977_io as io
a=io.read(io.BASE+'/independent_audit.json');p=a['projection'];v=p['inventory'];assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and v['returned_nodes']==55 and v['type_counts']==dict(blob=53,commit=0,tree=2)and v['human_omitted_nodes']==0 and p['complete_entity_bytes']==13471
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');intent=io.read(io.BASE+'/reading/intent.json')
text=f'''# E977 — Versioned candidate-control object inventory

21October2026. P0PASS_SCOPED_PROVENANCE;
P1COMPLETE_VERSIONED_TREE_METADATA_ONLY/predictionTrue.277closed/22originalpartials.

## Plain-language explanation

**Question.** Does the repository named in the already read paper provide a
versioned list of candidate outside-control objects?

**Approach.** Register one metadata-only Git tree request and apply separately
written tree interpreters. Keep every file payload unopened.

**Findings.** The provider returned a coherent, nontruncated55node tree with
53ordinary file entries and two directories. It lists a36050byte candidate
human transcription archive and a1467byte metadata table. Their reported object
identities give concrete targets for a separately registered provenance audit.
No repeated object identifiers occur in this tree.

**Limitations.** Names and provider IDs do not verify file contents, participant
independence, instruction adherence, semantic absence, rights or a historical
production mechanism. The paper and repository share provenance. This does not
repair E976's original claim-assembly partial. No control text, code, README,
published metric values, image or manuscript archive was opened.

**Next step.** Audit the pinned metadata table and transcription-archive manifest
under new protocols before reading any control text. Verify Git object identities
against acquired bytes, preserve separate producer/sample roles, and keep the
manuscript archive and published metric files closed. No native comparison or
automatic dataset download follows merely from this inventory.

## Exact source identities and one common reading

One ordinary verifiedTLS/no-followGET at the frozen GitHub API treeURL. Client
reports200/applicationJSON/declaredUTF8, complete13471bytes. EntitySHA256
84735f67ad7e396d44d5a7dbba3c0f2fd8eb6d5da4b42fb5bd9a290dc6e621ac .
This hashes exact acquired JSON, not referenced file contents. Clientheaders
are representations, not wire octets; network/proxy/cache behavior untraced.
No partial entity exists. Original source worker and both metadata workers/
controllers/outers ended0. One source/two programs is not two documentary witnesses.

Reported root treeSHA1 d076a7d081f35098fa405928239595afd2e75927 . This identifies
a tree, not a commit, author, date or licence. The requested symbolicHEAD is not
an immutable request URL; the returned tree identifier pins this observation.
No foreign ID is resolved with the repository's old-to-new commit mapping.

Candidate paths/identifiers observed in the permitted metadata projection:

|Candidate path|Reported bytes|Reported Git blob SHA1|
|---|---:|---|
|data/gibberish_transcriptions.zip|36050|e39a55b84387e398bf43019ebb47ce82eb89c5ba|
|results/metadata.csv|1467|cc34c01319d30fe66310765e54d97fca6a279264|
|README.md|4860|47a42eed602fa6dbbed18c9018a4f53059fdb3e0|

All55metadata nodes fit the frozen first80node window; omitted0. ONE common
ASCIIprojection{intent['projection_scalars']}scalars was fully displayed once,
COMPLETE_WINDOW, never reprinted. RawJSON machine-read by both validators,
integrity and closure steps; not pristine/zeroI/O. Derived all-node projection
SHA256 {v['all_derived_nodes_UTF8_SHA256']} .
No rawheader/privateerror or file contents were human-displayed.

## Correctness, labels and preservation

{len(q['cases'])}owned header/tree/source checks, nine malformed-packet cases,
four fresh fullflows, six real both-position failed/missing/deadline controls,
standalone/strictJSON/duplicatefinal and{len(o['cases'])}exact outer cases passed
before source. A uses regex/schema checks, B manual character/path/type checks;
both compare full derived outputs. Shared JSON/hash/OS/runtime/formalization
remain, not outside scholarly or semantic verification. All original frozen
bindings and PIDparent/rawstdio/config/input-before-after/terminal checks pass.

Inherited console strings/metadata labels in authorization, stage preparation
and freeze still say HEAD/no-body. They are inaccurate legacy labels: the
registered spec, exact request method, source packet, qualified GET contract
and controller command document ONE GET with a bounded JSONentity. Original
frozen files are preserved; those labels cannot support a no-body claim.

Twenty-two owned header-representation blank-line diagnostics are preserved
with exact hash-bound spacing notices; no rawline display, trimming or LFS/
attribute change. All other staged text passed the scoped lint check. Actual
header spacing, if reported at closure staging, receives its own narrow notice.

E976 remains the22ndoriginalpartial; its final/ledger/config/workers/normalclosure
stay absent. E901/E933 remain separate complete technical nonpasses. Old paper
tail15532, source closures, unknown exposures and all prior failed originals
remain unchanged. All candidate work DEVELOPMENT/potentially pretrained, not
blind or fresh native evidence. Native47TRAIN28VAL26FINAL/exclusions/split and
exposure logs/closedholdouts/raw/checksums/witnesses/uncertainty/LFS/map preserved.
All artifacts local/localCPU; no push/publish/contact/cloud/provision/reset.
GoalACTIVEtoabout1%remaining with finish reserve. No language/key/decipherment.
'''
io.local('data/metadata/E977_report_draft.md').open('xb').write(text.encode())
io.write('data/metadata/E977_closure_plan.json',dict(P0=a['P0'],P1=a['P1'],prediction_pass=True,latest_state_text='''## Latest E977 — versioned candidate-control inventory only

P0PASS/COMPLETE_VERSIONED_TREE_METADATA_ONLY/True. OneGET200/JSON13471bytes,
55nodes(53blobs/2trees), root d076a7d081f35098fa405928239595afd2e75927;
all55metadata nodes shown once/omitted0. Candidate human-transcriptionZIP36050B
and metadataCSV1467B identified with reported blobIDs; NO file payload opened.
Reported IDs/roles/producer independence/semantic absence not verified. Exact
report/exposure/final authoritative. Legacy HEAD/no-body console labels are
inaccurate; spec/requestpacket/actualGET contract authoritative, frozenunchanged.
E976 original partial/absences stay protected; no native or control-text use.
''',next_state_text='''## Active resumed research and next evidence question

Latest explicit user instruction: continue through replenished window to about1%
remaining with finish/checkpoint/localcommit reserve. Intervening10%goal-tool
objective stale; historical STOP preserved. No reset redemption by agent.

Next: newly registered scoped audit of E977's pinned metadataCSV and candidate
human-transcriptionZIP manifest, BEFORE reading control text. Establish sample/
producer roles, version/checksum and exclusions; Git provider labels are leads,
not verified original outputs or semantic absence. No source/client/tail rescue,
manuscriptZIP/publishedmetrics download, native feature/statistic/holdout role
change, old partial backfill, generic larger key/toy/grid or script execution.
E978 not yet registered. Maintain distinct witnesses and all closed scopes.
'''))
print('E977 exact metadata-only closure prepared; candidate objects identified, no payload/control/native admission.')
