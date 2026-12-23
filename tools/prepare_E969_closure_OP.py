from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E969_io as io
a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='PUBLISHER_LOCATION_LITERAL_ONLY'and a['prediction_pass']is True
for scope in ['E967','E968']:
 p=io.read('data/metadata/'+scope+'_process_partial.json');assert p['actual_HEAD_calls_started']==0 and all(not io.local(k).exists()for k in p['original_missing_paths'])
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');v=a['projection'];assert v['reported_status']==302 and v['selected_URL']=='https://www.preprints.org/manuscript/202602.0301/v1'and v['retained_entity_bytes']==0
text='''# E969 — One HEAD supplied a literal publisher location

21October2026. P0PASS_SCOPED_PROVENANCE;
P1PUBLISHER_LOCATION_LITERAL_ONLY/predictionTrue.269closed/21originalpartials.

## Plain-language explanation

**Question.** Can the still-unrequested catalogue DOI supply one publisher URL,
without guessing a route, following a redirect or collecting article text?

**Approach.** Register the same-work exposures and two original pre-source
partials, qualify/freeze/commit a clean release, await each stage's terminal,
then make one ordinary verified-TLS no-follow HEAD. Two separately implemented
location interpreters check the same immutable client metadata.

**Findings.** The client reported302 and exactly one Location meeting the frozen
literal grammar: https://www.preprints.org/manuscript/202602.0301/v1 . The complete
client header representation is781bytes, SHA256
a8742aa53ac986fe5ebdb59707758a4bada7be53cc5e80212b3256a19c3cb746 .
One logical opener call, zero response-body read calls and zero retained entity
bytes. No redirect was followed. The safe common metadata projection was read
once in full and its return recorded. All owned workers/controllers ended0.

**Limitations.** This supplies a literal source-routing lead only. It does not
authenticate author, title, date, version, article contents, access or method.
The raw header file is a client representation, not wire octets; backend/proxy/
TLS traffic is untraced. Owned body-read tripwires do not prove zero server-side
transferred bytes. One source/two programs/one observer are not independent
documentary witnesses. Structural fit and successful software are not translation.

**Next step.** After exact history/manual review and a separate preregistration,
consider one bounded publisher-page identity/method window at that exact returned
URL. Require a complete explicit generative/readout rule, specified inputs and
independent controls before any implementation/native test. No automatic follow,
DOI/SSRN/client/version/host rescue or another same-DOI namespace this cycle.

## Original failure preservation and correctness

E967original release-parent tracking partial and E968original authorization-order
partial remain failed/closed. Their source request counts stay0, all original
missing paths remain absent, their freezes/guards unchanged. E968launch permit
exists; no mistaken claim it was absent. E969is the SAME proposed work/catalogue
metadata, not a first-use/pristine/independent authentication claim. The old
ignored E896raw catalogue remains local-only and was not reopened or promoted.
Tracked seed/report provenance is separate from new actual runtime inputs.

Owned suites covered HEAD/exactURL/header/onecall/no-read tripwires, complete/
partial/overcap/duplicate/folded/invalid/error packets, exact URL/path boundary
cases, independent regex/manual scanners, malformed strictJSON, fresh positive/
negative/None/refusal finals, standalone and duplicatefinal, both-position real
failed/missing/deadline controls, and exact acquisition/analysis outer configs.
All passed before source acquisition. The real source returned complete headers,
not a qualification fixture. Shared JSON/schema/hash/OS/client assumptions remain.

No article/body/native transcription/image/feature/statistic/calibration or
holdout/split-role change. Native47TRAIN28VAL26FINAL, exposures/public exclusions,
all frozen negatives/closedbudgets/raw/checksums/uncertainty/separatewitnesses/
21originalpartials/LFS/old-newmap remain. No language/key/sound/meaning or
decipherment. All artifacts projectlocal, localCPUonly; no push/publication/
contact/GPU/Azure/provision/reset. Goal ACTIVE toward about1%, finish reserve.
'''
io.local('data/metadata/E969_report_draft.md').open('xb').write(text.encode())
io.write('data/metadata/E969_closure_plan.json',dict(**{k:a[k]for k in ['P0','P1','prediction_pass']},qualification_case_count=len(q['cases']),outer_case_count=len(o['cases']),latest_state_text='''## Latest E969 — one HEAD returned an eligible literal publisher location

P0PASS/PUBLISHER_LOCATION_LITERAL_ONLY/True. One logical HEAD, reported302,
one eligible literal https://www.preprints.org/manuscript/202602.0301/v1 .
Complete clientheader781bytes, bodyreads0/entity0; one safe projectionCOMPLETE.
No follow/article identity/method/native admission; all actual workers0-ended.
reports/E969_HEAD_LOCATION_READINESS_REPORT.md. E967/E968 original failures and
all absent outputs remain protected; no same-DOI namespace again this cycle.
''',next_state_text='''## Immediate next

Consider a new exact-history-gated preregistered publisher identity/method window
at E969's returned literal URL only. No automatic follow, DOI/SSRN/version/client/
host rescue or remembered-author search. Require complete rule+inputs/independent
control/semantic inverse before native admission. Preserve E967/E968 original
partials/absences and all closed budgets. Continue toward1% with finish reserve.
'''))
print('E969 positive routing-only closure prepared; no article retrieved or original partial repaired.')
