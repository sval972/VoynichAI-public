from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E960_io as io
a=io.read(io.BASE+'/independent_audit.json');x=a['analysis'];f=io.read(io.BASE+'/raw/frame.json');o=io.read(io.BASE+'/raw/origin.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None and x['resolution']==dict(row_count=490,prefix_matches=0,selected=None)and f['status']=='MAP_UNASSESSED'and o['Git_calls']==0
missing=['provenance.json','artifact.json',*[f'current_{i}.bin'for i in range(3)],*[f'git_{i}_{suffix}'for i in range(3)for suffix in ['stdout.bin','stderr.bin','launch.json','terminal.json']]]
assert sorted(p.name for p in io.local(io.BASE+'/raw').iterdir())==['frame.json','map.csv','origin.json']and all(not io.local(io.BASE+'/raw/'+p).exists()for p in missing)
io.write('data/metadata/E960_conditional_projection_field_note.json',dict(utc=io.now(),actual_frame_SHA256=io.sha(io.BASE+'/raw/frame.json'),actual_raw_filenames=['frame.json','map.csv','origin.json'],original_missing_paths=[io.BASE+'/raw/'+p for p in missing],no_historical_snapshot_calls=True,no_actual_code_hash_comparison=True,closure_exposure_fixed_projection_warning_not_artifact_existence_claim=True,explanation='The frozen closure field provenance_projection_not_raw_original_bytes=True describes how an eligible projection would be represented. No such projection was created because the old-prefix map lookup was unmatched. Original absent provenance/artifact/current/Git files stay absent. Preparation metadata parsing before registration is separately recorded, not erased.'))
draft='data/metadata/E960_report_draft.md';text=f'''# E960 — Foundation reference does not resolve in the registered old-commit map

21 October 2026. CLOSED P0 {a['P0']}; P1 {a['P1']}; prediction UNASSESSED/None.
Not a code mismatch, a failed scientific actor or a new original P0partial.

## Plain-language explanation

**Question.** Can the saved E002 metadata be tied to the foundation code snapshot,
and can that narrow E955's uncertainty about current versus historical code?

**Approach.** First look for the foundation report's literal4205e51 reference in
the old-commit column of the saved migration map. Freeze that rule before reading
historical code. Two independent parsers and fresh workers check the common
repository-evidence frame. Do not silently use an unmapped hash as a current ID.

**Findings.** The map contains490rows, but zero old IDs start with4205e51.
No snapshot was selected, no historical blob command ran, and no historical/
recorded/current code comparison took place. Artifact-to-aggregate linkage and
current-code equality remain unassessed here. Both checkers agree on that honest
stop; neither supplied missing evidence. E955's historical-execution limitation
and H006's physical-boundary limitation remain unchanged.

**Limitations.** This bounded map result does not prove that the commit is absent
from Git, that the foundation report's reference is wrong, or that no applicable
mapping exists elsewhere. The map's coverage for that reference is unresolved.
We did not inspect other commits, the new-ID column for alternate selection,
the history bundle or a different reference to rescue this scope. A source-code
hash match, had one been available, would still not prove parser-to-cache execution
or physical paragraph truth. Matching software outputs are not independent
historical witnesses or readers. No language/key/sound/meaning/decipherment;
structural fit is not translation.

**Next step.** Close this comparison at its registered identity limit. Preserve
the missing snapshot/projection paths. Do not rerun or substitute another commit
within E960. Select a distinct evidence question that can change manuscript
readiness, with prospective source/identity/support gates; no native statistics,
closed-grid retuning or old source-copy recovery follows from an unresolved ID.

## Exact evidence and scope of access

Only map.csv, origin.json and frame.json exist in the actual raw frame. All17
conditional provenance/artifact/current-code/Git-output-receipt paths remain
ABSENT. Exact list and fixed-field clarification:
data/metadata/E960_conditional_projection_field_note.json.
The closure exposure flag about projection representation is a semantic warning,
not evidence a projection exists. The actual aggregate-projection flag is False.

Map SHA256:
{io.sha(io.BASE+'/raw/map.csv')}.
Frame SHA256:
{io.sha(io.BASE+'/raw/frame.json')}.
The original mapping, all old/new references and raw sources remain unchanged.
Administrative release Git-show integrity checks are separate from the zero
scientific historical-snapshot commands; the latter must not be inflated by them.

Before registration, the complete41KB E002 aggregate result was machine-parsed
to inspect keys and selected provenance metadata, and the small artifact manifest,
foundation validation, foundation report and E002 protocol were read. This was
not zero result access; notice data/metadata/E960_preparation_exposure.json records
it. Its numerical result sections were not displayed or recomputed. During actual
frame preparation the unmatched map stopped before provenance extraction or code
copying. Integrity checks hash frozen current code/metadata files opaquely; they
are distinct from the unexecuted recorded-code comparison. Processed loci, line-
metrics CSV, raw transcriptions, source PDFs and images were not opened, even
to hash the processed corpus. Its recorded digest stays an unverified value.

## Qualification and actual process

26 owned map cases,11 complete fresh preparation/comparison flows,8 corrupted
frame refusals,6 real worker failure/missing/deadline controls in both positions,
standalone success,4 strictJSON checks and duplicate-final refusal passed.
Two exact outer paths have12 success/failure/refusal controls plus one required
Git-command failure with original frame/final paths absent. Owned mismatched
historical bytes yield a complete negative; changed current bytes are separately
reported; CRLF differences are not normalized. No actual historical blobs entered
qualification. Synthetic partial controls are not original research partials.

Actual preparation and comparison outer/controllers, both scientific workers and
all checked guards ended0. Source/config/frozen hashes, raw stdio/PIDparent chains
and absent conditional files checked. Configs created once at freeze; BUILD was
reserved for actual repository preparation after release/permit. No actual rerun
or backfill. One automatic-review timeout before registration commit did not launch
Git; read-only HEAD check and the permitted single retry succeeded. Its notice is
preserved, not a scientific actor failure or additional original partial.

260closed scopes/19originalP0partials; E901/E933 separate complete nonpasses.
Raw/checksums/separate versions/uncertainty/frozen negatives/splits/exposure logs/
47TRAIN28VAL26FINAL/exclusions/LFS/commit map and all old missing originals unchanged.
No corpus statistics/features/model/calibration/training/role change, external
query/download/page/image, GPU/install/cloud/push/publish/contact/reset. All new
artifacts/cache/TEMP projectlocal. GoalACTIVE toabout1%, latest23%remaining,
with finish/checkpoint reserve. No physical boundary or historical execution claim.

Protocol experiments/E960_E002_RECORDED_CODE_IDENTITY_PROTOCOL.md.
Final results/E960/v1/independent_audit.json.
'''
io.local(draft).open('xb').write(text.encode('utf8'));io.write('data/metadata/E960_closure_plan.json',dict(utc=io.now(),P0=a['P0'],P1=a['P1'],prediction_pass=None,latest_state_text='## Latest E960 — historical code comparison UNASSESSED at map identity gate\n\nP0PASS/NOT_READY_CONTRACT/None. Registered4205e51literal has0old-column prefix\nmatches in490rowmap; no selectedsnapshot/0historicalblobcalls/no codecomparison.\nRawframe onlymap.csv-origin.json-frame.json;17conditional originals ABSENT.\nNot commitabsence or a code mismatch; no alternatehistory/snapshot rescue.\nreports/E960_E002_RECORDED_CODE_IDENTITY_REPORT.md. Prior metadata-key buffer\nread documented, actualprovenance extractionunexecuted. Bothactors/controllers0-ended;\nhistoricalexecution/cachelineage/physicalparagraphtruth remainunverified.',next_state_text='## Immediate next — distinct evidence question, no snapshot substitution\n\nE960closed atold-prefix map limit; no alternatecommit/new-column/bundle lookup\nto rescue its comparison, original17conditional paths stayABSENT. E955current\nmarker code is documented, historicalcache linkageunverified. E959conditional\nrange tool supplies no physical inputs. E957paragraph/E958locator and older\nsource/native failures stayclosed. Choose a new decision-changing physical or\nsource-bound mechanism question; avoid genericlargergrids/locators/artificialwins.'))
print('E960 unassessed identity-limit report,17missing originals and closure plan prepared.')
