from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E961_io as io
from tools.E961_outcome import checked_projection
a=io.read(io.BASE+'/independent_audit.json');p=checked_projection(a,io.read(io.BASE+'/raw/0.json'),io.read('data/metadata/E961_tool_plan.json')['calls'][0]);assert a['prediction_pass']is False and p['window_scalars']==p['full_representation_scalars']==67 and p['unread_remainder_scalars']==0 and not p['literal_occurrences'];assert io.read(io.BASE+'/reading/return.json')['status']=='COMPLETE_WINDOW'
old='data/metadata/E953_exposure_log.json';same=p['full_representation_UTF8_SHA256']==io.read(old)['full_SHA256'];assert same
report='reports/E961_PORTA_POINTER_NEGATIVE_REPORT.md';draft=report.replace('.md','_draft.md');text=f'''# E961 — One fixed Porta/furtivis lookup supplies no pointer

21 October2026. CLOSED P0 {a['P0']}; P1 {a['P1']}; prediction False.
Proposed work/author/date/edition/mechanism UNASSESSED, not rejected.

## Plain-language explanation

**Question.** Can one institutional-domain lookup locate a primary item for a
possible source-bound encoding control, without inventing its rules from memory?

**Approach.** Register the proposed Porta/furtivis keys, one Gallica query, exact
literal pointer grammar and bounded reading before searching. Two programs process
one managed return. No link is opened. Treat a pointer as preparation for a later
identity question, not as a recovered encoder or a Voynich connection.

**Findings.** The tool returned only its generic empty-results message:67characters,
no candidate URL and no remainder. No historical work or rule was read, no author/
edition/date verified, and no source or dataset admitted. The same generic managed
representation hash also occurs in E953's saved exposure metadata. That is not
independent evidence about either work or proof of underlying search behavior.

**Limitations.** This is bounded pointer absence in one managed response, not
evidence that the proposed work or a usable mechanism does not exist. Search
indexing, completeness, backend/cache/server behavior and historical relevance
remain unknown. A returned publication/crawl timestamp would not date a book.
Separate program implementations do not create separate documentary witnesses or
human readers. The earlier machine-content-search exposure correction remains
authoritative; no first-use/pristine-source claim. No native language/key/sound/
meaning/translation/decipherment; structural fit is not translation.

**Next step.** Close this fixed locator without query/client/domain/year/edition/
suffix rescue or alternate book opening. Repeated generic author-title locators
have not supplied an operative rule. Review a distinct, specific historical
key/paired-reading evidence route from completed source metadata before another
retrieval proposal, preserving its identities/roles/uncertainty and old budgets.
This is a prospective direction, not an established available dataset or permission
to follow an unselected link. H002 still needs complete forward/inverse rules and
worked derivations; H006/H012 physical inputs remain unverified. No native test.

## Scope, process and scientific checks

Exact one query q='"Porta" "furtivis"',domains=['gallica.bnf.fr'],short.
STRING67scalars/serialized70UTF8bytes/window67/tail0/0occurrences/0uniqueURLs.
SelectedNone/predictionFalse/non-raised. Original954ASCIIscalar common projection
COMPLETE once after intent; no rerender or other page/asset/PDF/image request.
Full/window SHA256 {p['full_representation_UTF8_SHA256']}.
Empty remainder SHA256 {p['unread_remainder_UTF8_SHA256']}.
Comparison to E953 uses its metadata only ({old}), not an old raw return.
Managed representations are not verified HTTP entities or wire traces.

90 owned literal/window/representation/type/cap controls, four complete fresh
driver finals, eight closure outcome/promotion checks, six real failed/missing/
deadline controls in both positions, standalone success, four strictJSON checks
and duplicate-final refusal pass. Same exact immutable-config outer passes four
complete outcomes and five failure/refusal cases. Full final write and strict
reread qualified; original source/config/frozen hashes, raw stdio, commands,
PIDparent chains and all owned terminal receipts checked. Actual outer/controller/
two scientific workers and checked stages ended0; no pending reading intent.
Synthetic partial controls add no original research partial. No actual rerun.

Gallica's earlier two Greek viewer budgets remain CLOSED; no challenge bypass,
page-number/folio assumption, image endpoint inference or caption access. E958
negative and E960's17missing originals unchanged. Machine-keyword-search addendum
remains separate; no recursive old raw-note search performed in this preparation.
No public native/protected example body identified in this generic response.
No new corpus path/features/statistics/model/calibration/training/role change.
47TRAIN28VAL26FINAL/exclusions/LFS/old-newcommit map unchanged. All raw/checksums/
separate sources/witnesses/uncertainty/frozen results/splits/exposure logs preserved.

261closed scopes/19originalP0partials; E901/E933 separate complete nonpasses.
All new artifacts/TEMP/cache projectlocal; existing runtime readonly. No install/
GPU/cloud/push/publish/contact/reset. GoalACTIVE towardabout1% withcheckpointreserve.

Protocol experiments/E961_PORTA_PRIMARY_POINTER_PROTOCOL.md.
Final results/E961/v1/independent_audit.json.
''';io.local(draft).open('xb').write(text.encode('utf8'));tags=['registration','code_preparation','stage_preparation','build','qualification','outer_qualification','freeze','launch_gate','authorize_call','final','reading_prepare','reading_return','closure_preparation']
io.write('data/metadata/E961_closure_plan.json',dict(utc=io.now(),report_path=report,report_draft=draft,expected_projection_metadata={k:p[k]for k in ['representation','full_representation_scalars','serialized_return_bytes','window_scalars','unread_remainder_scalars','window_UTF8_SHA256','selected_URL','prediction_pass','tool_raised']},guard_tags=['OP_E961_'+t+'_v1'for t in tags],scope_description='One proposed Porta furtivis Gallica query, literal institutional pointer only',qualified_discovery_facts=dict(no_pointer_returned=True,work_author_date_edition_mechanism_UNASSESSED=True,no_record_PDF_image_or_source_opened=True,same_generic_representation_hash_as_E953_metadata=same,not_independent_historical_evidence=True,public_native_material_identified=False,prior_keyword_search_machine_exposure_addendum_preserved=True),closed_scopes=261,previous_latest_id='E960',latest_state_text='## Latest E961 — proposed Porta source pointer not returned\n\nP0PASS/NO_CANDIDATE_IN_REGISTERED_WINDOW/False. ONE fixed Gallicaquery, generic\nSTRING67/serialized70/window67/tail0/0URLs/no open. Work-author-date-edition-\nmechanism UNASSESSED/notabsence; no query/domain/edition/suffix rescue.\nreports/E961_PORTA_POINTER_NEGATIVE_REPORT.md.90ownedcases/fullprocess and\nclosure-outcome controls pass, actualouter/controller/2actors0-ended; one954\nASCIIscalar originalprojectionCOMPLETE. SamegenericSHA asE953notindependenthistory.',next_state_text='## Immediate next — concrete key/paired-reading evidence before another locator\n\nE961fixedlookup closed; no generic author-title/domain/edition rescue. Review\ncompleted report/explicit metadata links for a distinct historical key plus\npaired known reading that could constrain a forward/inverse mechanism. No such\nsource admitted yet. Do not content-search raw literature notes/returns; machine\nkeyword-exposure addendum authoritative. E96017absences/E957branch/all old gates\nremainclosed, H006/H012physicalinputs unverified; no native or holdout test.',closure_note='E961 CLOSED one Porta-furtivis Gallicaquery/generic67character emptyresult/zeroURLs/P0PASS-P1negative-False/workidentity-rulesUNASSESSED/no sourceopen;261closed19originalpartials/allownedended/oldbudgets and machine-exposure uncertainty preserved.'))
print('E961 bounded negative report and closure plan prepared; no work identity or source admission.')
