from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E979_io as io
a=io.read(io.BASE+'/independent_audit.json');p=a['projection'];t=p['metadata_table'];assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and t['data_record_count']==45 and t['column_count']==3 and t['header']==['text','specialist','group']and t['decoded_bytes']==1467 and t['raw_line_endings']==dict(CRLF=46,LF=0,CR=0)
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');i=io.read(io.BASE+'/reading/intent.json');runtime=q['runtime_qualification'];assert runtime['status']=='PASS'
text=f'''# E979 — Pinned metadata bytes and45records verified

21October2026. P0PASS_SCOPED_PROVENANCE;
P1PINNED_MULTIRECORD_METADATA_TABLE_ONLY/predictionTrue.279closed/23originalpartials.

## Plain-language explanation

**Question.** Can we verify and parse the exact candidate metadata table before
opening human-produced text?

**Approach.** Make the still-unattempted first request under a new registration.
Two programs independently decode the provider's base64 and parse CSV, comparing
the full table while checking the frozen content identifier.

**Findings.** Both agree on1467decoded bytes and45records with three columns:
text, specialist and group. All46CRLF line endings are retained; no rows,
duplicates, whitespace, case or unknown values were rewritten. The group field
contains classroom, experimenter and agnostic labels. Specialist values include
literalNA; these must remain unknown rather than becoming0 or an invented answer.
The decoded bytes match the previously reported Git blob identity.

**Limitations.** Metadata rows are not independently verified writers. Labels
do not prove prompt adherence, semantic absence, historical relevance or a
manuscript production process. The paper and repository share provenance.
No transcription archive, participant passage, README, code, published metric
values, image or native corpus was opened. This does not repair E978 or E976.

**Next step.** Register an audit of the separately pinned candidate transcription
ZIP's central-directory manifest, without decompressing member payloads. Check
its sample-name relationship to this preserved table before admitting any text
or assuming producer independence. Documentary role definitions remain needed;
do not infer the agnostic label's meaning from its spelling or count alone.

## Exact identity, representation and original exposure

One ordinary verifiedTLS/no-followGET at the frozen Git blob APIURL. Client
reports200/applicationJSON/declaredUTF8, complete2309JSONbytes, SHA256
f68a0030623327f0a8985387ef95394a7f63cfdc925ce0d9d7303cf59a989cf2 .
No partial entity exists. Client header representation is not original wire;
DNS/proxy/cache/physical request behavior not traced. RawJSON preserves the
base64 content including33ASCII whitespace characters. The decoded1467CSVbytes
are exactly reconstructible from this raw record, not a replacement source.

Decoded CSV SHA256
0a7c0572a62cd51bf6a4057779a3a19e8e87fa66daad107235d0abd1e343c474 .
SHA1 over the Git blob type/length/NUL prefix and exact bytes independently
matches cc34c01319d30fe66310765e54d97fca6a279264 . This is a content binding,
not authorship/date/rights/semantic authentication; foreignGit IDs are not mapped
through the490row historical REPOSITORY commit map.

ONE original common ASCIIprojection{i['projection_scalars']}scalars fully read
once, COMPLETE_WINDOW. All45metadata records fit, blankrecords0/columns3. RawJSON
and decoded bytes were machine-processed by both algorithms and integrity steps;
not pristine, zeroI/O or independent source witnesses. No rawheader/privateerror
display or sample-text feature/statistic/calibration/holdout operation occurred.

## Scientific correctness and original processes

{len(q['cases'])}owned header/blob/base64/CSV/source cases, nine malformed
packets, four fullflows, six both-position real failed/missing/deadline controls,
standalone/strictJSON/duplicatefinal and{len(o['cases'])}exact outer cases passed
before source. A uses standard base64/csv parsers; B manual alphabet/padding and
CSV-state logic. They share JSON/hash/OS/runtime/formalization by one agent,
not external scholarly verification. Full derived outputs agree, including
all records, blank/line-ending counts, hashes and identity. Request worker,
two metadata actors and both controllers/outers ended0 with rawstdio/PIDparents/
config/input-before-after/frozenhash/strict-final checks.

E978failed before source because a built-in module has no separate file.
E979adds{len(runtime['owned_descriptor_cases'])}bounded runtime descriptor checks,
records file-backed versus built-in modules and selected executable/supporting
DLL fingerprints, then rechecks the snapshot at freeze/permit. No per-builtin
file hash, fullenvironment or OS-loaded-image/module-execution proof is invented.
Original E978freeze/raw/run/reading/final/normalclosure remain ABSENT.

The first E979preparation caught a syntax typo before manifest/qualification/
freeze/source. First unrun helper/freeze/close editions and failed guard/log are
retained. Preparationv2corrected that typo and selected its own successful guard;
scientific source/size/CSV/base64 criteria stayed unchanged. No original failed
guard was rewritten or counted as successful. Header-spacing notices preserve
exact owned/actual client representations without trimming or LFS changes.

E976claim partial, E978freeze partial and all23originalpartial absences preserved;
E901/E933 remain separate complete technical nonpasses. E976tail15532 and all
old source/control grids stay closed. Native47TRAIN28VAL26FINAL/exclusions/splits/
exposures/closedholdouts/raw/checksums/witnesses/uncertainty/frozennegatives/LFS/
map unchanged. All candidate work DEVELOPMENT/potentially pretrained. Everything
local/localCPU; no install/push/publish/contact/cloud/provision/reset. GoalACTIVE
toabout1%remaining with finish reserve. No language/key/cipherfamily/decipherment.
'''
io.local('data/metadata/E979_report_draft.md').open('xb').write(text.encode())
io.write('data/metadata/E979_closure_plan.json',dict(P0=a['P0'],P1=a['P1'],prediction_pass=True,latest_state_text='''## Latest E979 — pinned metadata table verified, no participant text

P0PASS/PINNED_MULTIRECORD_METADATA_TABLE_ONLY/True. FirstGET200/JSON2309bytes,
decoded1467CSVbytes/Gitblobcc34c01319d30fe66310765e54d97fca6a279264 verified;
decodedSHA2560a7c0572a62cd51bf6a4057779a3a19e8e87fa66daad107235d0abd1e343c474.
45records/3columns(text,specialist,group),46CRLF/0bareLF/0bareCR, blank0.
OnecommonreadingCOMPLETE; NAunknownvalues retained. Records are not verified
independent producers or semantic labels. No transcriptionZIP/participantbody/
README/code/publishedmetrics/native archive opened. E976/E978original partials
and allabsences remain. reports/E979_PINNED_CONTROL_METADATA_REPORT.md.
''',next_state_text='''## Active resumed research and next evidence question

Latest user: continue replenished window toabout1%remaining with finish/checkpoint/
localcommit reserve. Intervening10%goal-tool objective stale; no agentreset.

Next: separately register E977pinned candidate human-transcriptionZIP manifest
and exact-name linkage to E979metadata, WITHOUT decompressing member payloads.
Verify content identity and preserve source filenames/uncertainty/NA/exposure;
rows/labels are not producer independence. Documentary role definitions remain
needed before choosing data roles or fixed outside-control diagnostics. No
manuscriptZIP/publishedmetrics download, native feature/statistics/holdout role
change, old partial backfill, paper/tail/client rescue or generic larger grid.
E980notyetregistered; all closed scopes remain closed.
'''))
print('E979 metadata-table closure prepared: exact identity/45records, no writer-independence or semantic inference.')
