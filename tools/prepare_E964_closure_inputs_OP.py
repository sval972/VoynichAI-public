from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E964_io as io
from tools.E964_ledger_assembly import assemble
from tools.E964_claims_A import check as A
from tools.E964_claims_B import check as B
io.guard('OP_E964_reading_return_v1');w=io.read(io.BASE+'/window_audit.json');p=w['metadata']['projection'];assert w['P0']=='PASS_SCOPED_PROVENANCE'and w['window_ready']and p['full_representation_scalars']==208 and p['unread_remainder_scalars']==0 and not p['record_identity_literals_pass']
d=dict(assessable=False,claims=[],observations=['The one original common projection contains only a tool access-error representation, without article text.'],inferences=[],unknowns=['The proposed source identity, unit definition, complete rule, source roles, independent controls and semantic inverse are unassessed. The tool error does not establish HTTP status, failure cause, entitlement, source absence or method deficiency.'],public_native_text_example_observed=False);frames={r['role']:io.read(r['result'])['result']for r in w['actors']};ledger=assemble(d,frames,io.sha(io.BASE+'/reading/return.json'));x,y=A(ledger,frames),B(ledger,frames);assert x==y and x['prediction_pass']is None and x['secondary_control_prediction_pass']is None and x['semantic_documentary_gate']is None and x['global_literal_words']==0;io.write('data/metadata/E964_human_decisions.json',d)
i=io.read(io.BASE+'/reading/intent.json');q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json')
io.write('data/metadata/E964_closure_plan.json',dict(utc=io.now(),P0=x['P0'],P1=x['P1'],prediction_pass=None,secondary_control_prediction_pass=None,semantic_documentary_gate=None,latest_state_text='## Latest E964 — catalogue-grounded unit-method source unavailable\n\nP0PASS/UNASSESSED_SOURCE_IDENTITY_OR_CONTEXT/primaryNone/controlNone/semanticNone.\nONE literalDOIopen fromE896index18 returned toolaccesserror STRING208/serialized225/\ntail0/no article/0quotes; identity, unitdefinition, complete rule and controls\nUNASSESSED/not paperdeficiency. reports/E964_UNIT_METHOD_READINESS_REPORT.md.\nSeparate constructors and claim checkers/controller0-ended; originalcommon\nprojectionCOMPLETEonce. Scanner Unicodeboundary failure and helperCRLF failure\npreserved before source; qualifiedv2 fixedimplementation, criterionunchanged.\nRoute/readinessbranch CLOSED/no alternateURL-version-client-window rescue.',next_state_text='## Immediate next\n\nE964unit-method source route CLOSED; no rules inferred from title/accesserror.\nE963generic remembered-author libraryhuntstop remains; LR016LSA overlapclosed.\nSelect a specific evidence question or named distinct mechanism/newprediction\nafter completed-entry review, preserving E708/E959 and all negative gates.\nNo protected/native corpus values without a separately justified TRAIN-only\nprotocol; no physicalunit/semanticanchor/dataadmission from documentary failures.\nContinue authorized allowance towardabout1%, keeping finish/checkpoint reserve.'))
body=f'''# E964 — Catalogue-grounded unit-method source remains unassessed

21October2026. CLOSED P0PASS_SCOPED_PROVENANCE;
P1UNASSESSED_SOURCE_IDENTITY_OR_CONTEXT. Primary unit/rule, secondary source/control
and separate semantic documentary predictions allNone. No article text delivered.

## Plain-language explanation

**Question.** Does a specifically catalogued paper supply a reproducible definition
of writing units and an explicit rule, with control evidence separate from meaning?

**Approach.** Use the literal DOI and title from E896, register one request and a
fixed window, qualify separate window and claim programs, then read one original
common projection. We did not infer a method from the paper's terminology.

**Findings.** The tool returned an access-error message, without article content.
Every method question remains unassessed. The zero-quote annotation and all source
process receipts are retained; no operational rule or native alphabet was admitted.

**Limitations.** This is a tool-reported error, not an HTTP-status or server-cause
diagnosis. It does not show the paper absent, deficient or wrong. Software agreement
does not provide independent historical readers, source authentication or meanings.

**Next step.** Close this source window without another host/version/client/format.
Review a specifically justified evidence gap or distinct mechanism prediction.
E963's stop on remembered-author library hunts and E708's stop on default generic
key/false-crib demonstrations remain in force. No native evaluation follows.

## Source identity, exact scope and honest failure

E896 index18 reports DOI10.4000/16k0a and title Singulion Structure and the Voynich
Manuscript. Those remain catalogue assertions, not newly authenticated authorship,
title/date/version/contents. Bounded DOI history UNKNOWN and completed Markdown
review do not establish firstuse/pristine/independent exposure. Prior review caught
the LSA DOI overlap in LR016; that older article and closed access budget were not
reopened. E897/E898's different unavailable sources remain separate witnesses.

ONE web.run open https://doi.org/10.4000/16k0a at lineno0,response_lengthlong.
The normal tool return reports inaccessible source; tool_raisedFalse does not imply
article access. Internal redirects/HTTPcounts/DNS/TLS/parsing/service behavior are
opaque. No HTTPstatus/paywall/entitlement/backend diagnosis, alternate URL, search,
cached source, copy, image, PDF, OCR, model, code, native or protected-body request.

STRING208Unicode scalars / serialized225UTF8bytes / window208 / remainder0.
Full/windowUTF8SHA256 {p['full_representation_UTF8_SHA256']}.
Empty-tailUTF8SHA256 {p['unread_remainder_UTF8_SHA256']}.
Wrapper/representation hashes are not original HTTP-entity or wire-byte checksums.
Zero necessary identity occurrences; no article identity, operational unit boundary
policy, complete rule, source role, independent controls or semantic inverse claim.
Bounded literal predictionFalse concerns the returned error string only; the actual
method predictions areNone. Do not report this as a failed method experiment.

ONE original common ASCII projection {i['projection_scalars']}scalars displayed completely
once/COMPLETE_WINDOW; no A/B source-body reprint or shortened/expanded rendering.
The human annotation contains0literal claims/0quotedwords across both roles,
preserving observations and unknowns separately. False public-native observation
flag concerns only this error return, not the inaccessible article's contents.
Native examples/aggregates were not supplied. All local holdouts/splits/exclusions
and prior unknown keyword-search machine extents remain unchanged.

## Readiness distinctions and relevance to decipherment

The prospective primary gate needs a source-identified operational unit definition
AND complete reproducible rule. The separate support gate needs source/version/role
support AND independent known-script worked controls. A semantic inverse requires
further independent meanings/complete forward-inverse/ambiguity evidence. None is
licensed by matching literals, structural patterns, notation names or provenance.
All gates remain unassessed because the source is unavailable in this window.

E813's hinted physical instrument failed its complete printed-source gate; E815
stopped technically after three complete pages and one truncated response. Those
are different outcomes, neither a native reading. E834/E835 still lack complete
physical word derivations; E955's current parser flags are marker presence rather
than independently mapped physical paragraphs. E959's exact conditional ranges
cannot create physical truth. E964 adds no missing physical or semantic evidence.

## Scientific correctness and preserved implementation failures

Successful revised qualification has {len(q['cases'])} owned source-window cases and
{len(q['claim_cases'])} claim/schema/readiness cases. Separate regex/manual ASCIIword
scans, exact Unicode/newlines/cutoff/64-65literal/type/argument/time/cap controls
pass. Claims keep scope/current-other-general, confidence, explicit/ambiguous spans,
25-versus26totalwords, primary/control/semantic prerequisites, unknown/quarantine
and role disagreement distinct. One human annotation cloned into two role records
is not two readers; short anchors cannot certify their semantic interpretation.

Six fresh complete window/claim flows cover positive, negative, unassessed,
quarantine, malformed-wrapper refusal and caught tool exception; each writes and
strictly rereads its final. Twelve real failed/missing/deadline controls cover
both positions in BOTH phases. Four strictJSON/duplicate/nonfinite/badUTF8 controls,
duplicate final-key refusal and standalone fresh-worker success pass. Both exact
pre-existing-config outer entries pass {len(o['cases'])} success/failure/missing/deadline/
missingconfig/occupied-output cases; configs are never recreated. All controlled
children ended. Surrogate readings are explicitly owned tests, not human source views.

First qualification v1 caught a genuine reference-scanner mismatch: copied code
retained a DOI-specific right-delimiter rule for the second new title literal.
The registered rule is an ASCIIword boundary for both. Owned Unicode/emoji input
made the implementations disagree before any request. Original reference, worker
snapshot, qualifier, guard and fixtures remain unchanged. New B_v2 corrects the
implementation, not the criterion, and v2 qualification uses its own subtree.

The first correction helper then failed before creating any revised file because
its multiline match expected LF while copied code retained CRLF. That failed
helper/guard is preserved; v3 normalizes the NEWcode edition for the replacement,
retaining old bytes. One attempted shell edit was rejected by PowerShell parsing
before Python execution; no file changed. These pre-source qualification/helper
failures are not new original scientific partials or rewritten source outcomes.

Committed preregistration and qualified frozen release precede the sole open;
terminal launchpermit and exclusive intent precede source UTC. OP007 exact stage
dispatch, source/config/frozen hashes and rawstdio/PIDparent/terminal chains are
checked. Static configs created once atfreeze, claims runtime only after reading.
Actual two window actors/controller ended0; final claim actors/controller must
end0 before closure seals. No actual rerun, backfill, new threshold or source rescue.
Shared agent/OS/stdlib/hash/service assumptions remain. No independent peer review.

## Preservation

264closed scopes/19originalP0partials; E901/E933 separate complete nonpasses.
All old source/witness/checksum/uncertainty/frozennegative/split-exposure/LFS/map/
missing-original records unchanged. No feature/statistics/calibration/training/
native-unit or decoder admission, no newenv/GPU/Azure/push/publish/contact/reset.
All artifacts/cache/TEMP projectlocal;32MiBcap including archives/seal reserve.
GoalACTIVEtowardabout1%remaining, latest15%, finish/checkpoint/localcommit reserve.
Structural fit is not translation; no language/cipherfamily/key/meaning/decipherment.

Protocol experiments/E964_SINGULION_UNIT_METHOD_READINESS_PROTOCOL.md.
Final results/E964/v1/independent_audit.json.
'''
io.local('data/metadata/E964_report_draft.md').open('xb').write(body.encode());io.write('data/metadata/E964_closure_preflight.json',dict(utc=io.now(),primary=None,secondary=None,semantic=None,quote_words=0,claim_A_B_preflight_agree=True,actual_claim_actors_not_yet_executed=True));print('E964 unassessed zero-quote annotation and plain-language closure draft prepared after original reading.')
