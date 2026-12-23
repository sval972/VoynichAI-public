from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E966_io as io
io.guard('OP_E966_final_v1');a=io.read(io.BASE+'/independent_audit.json');p=a['projection'];expected=dict(group_count=2,observed_row_count=42,matching_row_count=0,occurrence_count=0);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is False and a['P1']=='NO_EXPLICIT_CALIBRATION_LABEL_IN_RETAINED_METADATA'and{k:p[k]for k in expected}==expected and p['selected_record']is None
io.write('data/metadata/E966_closure_plan.json',dict(utc=io.now(),P0=a['P0'],P1=a['P1'],prediction_pass=False,expected_projection_metadata=expected,latest_state_text='## Latest E966 — no explicit calibration-label lead in retained optical metadata\n\nP0PASS/NO_EXPLICIT_CALIBRATION_LABEL_IN_RETAINED_METADATA/False. ExistingE558\nf1r metadata only:2groups/42rows/0lexicalmatches/selectedNone. Bothscanners and\ncontroller0-ended; no new source/pixel/view/corpus/statistical/calibration access.\nreports/E966_RETAINED_CALIBRATION_LABEL_REPORT.md. Not collection-wide absence\nor reference/ink truth; exactlabelquery CLOSED/no synonym/substring/rescan rescue.\nE568band/viewbudget remains CLOSED, physicalcontinuity UNKNOWN. Actualmetadata\nwholeJSON access and preparatoryschema reads disclosed; not sourcefree math.',next_state_text='## Immediate next\n\nE966 supplies no calibration-label lead in retainedf1r listings. Do not infer\nphysical calibration or search more optical variants from that negative.\nE965/E964 source-method windows CLOSED/UNASSESSED; E963libraryhuntstop remains.\nA new experiment needs a specific independently grounded evidence dependency\nor distinct mechanism/newprediction, preserving E708/E959 and oldclosedgrids.\nContinue allowance goal towardabout1%, with finish/checkpoint/localcommit reserve.'))
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');body=f'''# E966 — No explicit calibration-label lead in the retained f1r inventory

21October2026. CLOSED P0PASS_SCOPED_PROVENANCE;
P1NO_EXPLICIT_CALIBRATION_LABEL_IN_RETAINED_METADATA; predictionFalse.
LOCAL METADATA ONLY, not an artificial source-free study or optical measurement.

## Plain-language explanation

**Question.** Do the file labels already saved from the f1r optical collection
explicitly name a calibration or reference artifact? Such a lead could help
document a missing input before any future brightness or ink comparison.

**Approach.** Register a fixed list of exact words and separator rules before
searching the retained inventory. One program uses a regex; another independently
walks tokens and gaps. Keep every row, source order, duplicate ID and exact span.

**Findings.** All42rows in the two retained groups pass the typed metadata contract.
No label contains an eligible calibration/reference term. No candidate is selected.
The check therefore supplies no documented label lead for calibration.

**Limitations.** A filename-like label cannot certify calibration even when it
mentions it. These listings may be incomplete; reference material might have an
unrecognized name, live elsewhere or appear within an image. This does not show
that calibration was absent, interpret wavelength codes or establish physical ink.
Both programs inspect the same dependent collection, not independent witnesses.

**Next step.** Close this exact label check without expanding synonyms, substrings,
folders, source variants or the old view budget. Do not normalize images or regrade
the faint connector from this negative. A future calibration study needs separately
documented physical reference inputs; independent meanings are still also missing.

## Source and precise result

Exact input results/E558/observed_child_metadata.json, SHA256 {io.sha(io.SOURCE)}.
Its existing E558report manifest binds the same bytes. E558's independently checked
directory inventory reports four processed and38raw rows. Here we count only the
two retained groups and42metadata rows, not image pixels, bands verified physically,
calibration artifacts or independent native samples. Original data are unchanged.
Every ordered label projection and duplicate is retained separately in A/Bresults.

New counts:2groups,42rows,0matchingrows,0eligibleoccurrences,selectedNone. Prediction
False means only that no registered exact lexical term occurs in these raw_name_text
fields. Original source order and all rows survive; no uncertainty flag or invalid
row is discarded. Neither folder is a new independent documentary confirmation.
The old label field is derived from directoryHTML and can include accessibility
text; it is not certified actual filename, file type or correct physical folio.

Eligible ASCIIcasefold whole-alphanumeric tokens are calibration,calib,reference,
reflector,white,dark,flatfield and flat plus1..3ASCIIspaces/underscores/hyphens plus
field. Source labels are not otherwise normalized, URL-resolved or entity-decoded.
Illumination-like codes are not translated into wavelengths or reference semantics.
This preserves the prospective weak name-lead criterion, not a semantic classifier.

E560attributes exposure/reference-reflector calibration and processing to the
release documentation; E561/E568 do not independently establish calibration or
comparable reflectance. E966does not refute those statements. E568's two-label
extension remains closed, its geometry failure preserved and continuity UNKNOWN.
No more band/target/crop/tone/mask/registration/threshold or optical-view variant.

## Honest access and exposure boundary

Before registration, two exact folder-history lookups returned UNKNOWN in the
bounded index; completed E558 explicitly records those prior requests. Its report
and manual completed optical-entry review remain authoritative. An index miss does
not prove firstuse/independence/pristine exposure. f1r is already exposed TRAIN/
development, not fresh confirmation. No split, public exclusion or role was changed.

Preparation loaded the WHOLE existing metadataJSON buffer to display schema keys
and types. That is metadata machine access, not zero source-fileI/O. Actual fresh
workers each parse the full metadata buffer; additional schema/hash/closure checks
are not a universal OS/libraryI/O trace. The JSON includes old derived strings/tags.
No separate rawHTMLbody or closed tail was reopened/reparsed. No label values were
human reprinted in the schema checks or final result summary. This report quotes
no source labels. Complete machine label outputs remain preserved for audit.

Zero new network/source/payload requests, TIFF/header/pixel decodes, manual source
views, native transcription/corpus values, new features/statistics/calibration or
holdout access. These are scoped code/action facts, not a global historical machine-
exposure guarantee. The21October keyword-search UNKNOWNextent addendum remains.
No new raw-source copy exists by design; the old immutable inventory is the input.

## Scientific correctness and process

{len(q['cases'])}owned lexical/schema/order/cap cases pass independent regex and manual
token-gap implementations. Controls include ASCII/Unicode boundaries, exact flat-
field gaps, false substrings,16/17matches,800/801scalar labels,64/65rows, duplicates,
separate groups, source-order selection, bad IDs/types/schema/uncertainty and
unsupported rows. Positive and negative expected outcomes prevent an always-refuse
loophole; invalid data yieldNone, not a fabricated empty complete listing.

Four complete fresh final-write/strict-reread flows cover positive, negative,
refused and empty-row inputs. Six real failed/missing/deadline controls cover BOTH
actor positions and retain original absent outputs. Four strictJSON/duplicate/
nonfinite/surrogate/badUTF8 controls, duplicate-final refusal and standalone worker
success pass. Exact immutable-config outer has four full outcomes and five failure/
missingconfig/occupied-output controls; no config is recreated or output overwritten.
All owned controlled workers ended; tests use invented metadata only.

Actual producer, reference and controller ended0/no deadline. Source-before-after,
frozen code/config/runtime hashes, rawstdio, commands, parent/child and terminal
chains checked. Register/localcommit preceded predicate implementation, qualified
committed freeze and terminalpermit preceded the first original evaluation. OP007
checked stage mapping used. No actual rerun/backfill or post-outcome predicate change.
Shared agent/OS/JSON/hash assumptions and schema interpretation remain limitations;
program agreement is no second physical or semantic reader.

266closed scopes/19originalP0partials; E901/E933 separate technicalnonpasses.
Preserve all sourcebytes/checksums/witnesses/uncertainty/frozennegative/split-exposure/
holdout/LFS/old-newmap/conditionalabsence records. All new artifacts/cache/TEMP inside
project;16MiBscope inclarchive/sealreserve, existingruntime readonly. No install/
GPU/Azure/push/publish/contact/reset. GoalACTIVEtowardabout1%remaining, latest12%,
finish/checkpoint/localcommit reserve. Structural fit is not translation; no
language/cipherfamily/key/sound/meaning/decipherment established.

Protocol experiments/E966_RETAINED_OPTICAL_CALIBRATION_LABEL_PROTOCOL.md.
Final results/E966/v1/independent_audit.json.
'''
io.local('data/metadata/E966_report_draft.md').open('xb').write(body.encode());print('E966 bounded negative and plain-language no-calibration-admission report prepared; no labels displayed.')
