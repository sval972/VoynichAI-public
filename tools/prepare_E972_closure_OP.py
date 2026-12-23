from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E972_io as io
a=io.read(io.BASE+'/independent_audit.json');p=a['projection'];assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='NO_CANDIDATE_IN_REGISTERED_WINDOW'and a['prediction_pass']is False and p['window_scalars']==8000 and p['unread_remainder_scalars']==5712 and not p['literal_occurrences']
q=io.read(io.BASE+'/qualification.json');i=io.read(io.BASE+'/reading/intent.json');assert i['projection_scalars']==9257
draft='reports/E972_MAXIMILIAN_LOCATOR_REPORT_draft.md';text=f'''# E972 — Search returned documentary content but no eligible project-path literal

21October2026. P0PASS_SCOPED_PROVENANCE;
P1NO_CANDIDATE_IN_REGISTERED_WINDOW/predictionFalse.272closed/21originalpartials.

## Plain-language explanation

**Question.** Can one project-domain query locate an eligible page pointer for
the Maximilian II cipher example named in LR012?

**Approach.** Register one exact query from LR012's named artifact and LR080's
documented DECRYPT project. Two independent scanners apply a frozen narrow URL
grammar to the same first8000scalars. Read one common original projection once.

**Findings.** Search returned excerpts and bibliographic information, but zero
URLs met the exact proposed grammar. The visible project homepages have no path
or usewww; a PDF route contains a forbidden dot; DOIlinks are outside the host.
These are ineligible under the unchanged rule. No selected URL, artifact, key,
answer or benchmark is admitted. The window also names a distinct2024study,
Cipher Key Instructions in Early Modern Europe: Analysis and Text Edition.
This is an indexed title/year assertion, not authenticated contents or authorship.

**Limitations.** This is not an empty search, resource absence or a refutation of
the cipher. The restrictive grammar can exclude legitimate routes. The5712scalar
tail is CLOSED. Search snippets are not original manuscript/key evidence, and
their language/multilingual-method statements have not been replicated here.
One source/two programs/one observer is not independent documentary verification.

**Next step.** Close this locator without query/grammar/URL/client/DOI rescue.
Stop generic known-cipher project queries without a new concrete pointer; do not
switch to another LR012example. A separate bibliographic question about the NEW
2024key-instructions title could be considered after history/manual review.
It must not fetch excluded Maximilian links, repair this result or read the tail.

## Exact source representation, exposure and result

ONE web.run search_query q='"Maximilian II" "cipher" "key"', domain de-crypt.org,
short. Managed backend/cache/HTTP/request counts untraced; no open/click/find or
article/PDF/image/key/transcription/answer/data/code/model request. The response
is normal STRING13712scalars/serialized14056UTF8bytes, not a sourceHTTPentity.
FIRST8000read,5712retained CLOSED. Full representation SHA256
9de86c4657fd397a8010c9b75f1094c97962a9c571849899062ae324b7679d61 ; window
ee0d52fa9bd2eab858fbe9d65b85b0fc1a3c537e39c73a8209661af64752dae4 ; tail
f4e6ab9d4fd7946706748b34f404d26a4850a151d2eda5efdbbd5649407c84dc .
Whole return machine parsed/count/hash-bound, not pristine or machine-unseen tail.
ONE original commonASCIIprojection9257scalars COMPLETE once; no reprint/expanded
context/tail. Exact source order/duplicate/boundary rules preserved.0occurrences/
0unique candidates/selectedNone/False. No source-truth claim from locator syntax.

Prior namespace indexUNKNOWN does not erase LR080's known project/terms exposure
or LR012's named example and supplied German cue. Whole historical control stays
DEVELOPMENT/potentially pretrained; not blind confirmation/native language prior.
No public native strings were deliberately requested or admitted; unrelated
source references and unlocated prior exposures are not certified pristine.

## Correctness, qualification failure and actual processes

{len(q['cases'])}owned literal/window/schema/boundary/cap cases pass, including
240/241path lengths, whole-string scheme/host restrictions, forbidden dot/query/
fragment/credentials/ports/Unicodepath, sourceorder/duplicates/cutoff/20-21matches/
5-6candidates. Four fresh fullfinal flows and closure-class forgery controls pass;
six real both-position failed/missing/deadline controls, standalone/strictJSON
and exactimmutableouter fourcomplete/fivefailure cases pass.

Original outerqualificationv1 retained a stale e-rara positivefixture and failed
its expected-positive assertion. The new DECRYPT predicate correctly rejected
that old-domain string. No source or freeze had run. Original script, partial
owned outputs, failed guard/log and manifest remain preserved. Prospective outer
v2uses an owned DECRYPT fixture in a new subtree. Freezerv2/manifestnewedition
bind exact new stages; sourcequery/grammar/criteria unchanged. See
data/metadata/E972_outer_revision.json. No successful original guard fabricated.

Qualified frozenrelease committed before launch; exact terminal awaited before
authorization/query. Both actual actors/controller/outer returned0/ended, with
config/source-before-after/hash/PIDparent/rawstdio/terminal checks. Pure closure
classifier independently checks P1against immutable source projection; failed
qualification is not relabeled a scientific source failure or paper result.

No native/sourcebody/image/features/statistics/calibration or holdout/split-role
change. E007minimumsupport/causal limits, E847reservedpublic/unlocateduncertainty,
E970quarantine/closedtail, E971fixedcountermodelstop, E962Borg/Copialeclosures and
E963libraryhuntstop preserved. E967/E968original partials/all missing outputs
remain protected. Raw/checksums/uncertainty/witnesses/frozennegatives/splits/native
47TRAIN28VAL26FINAL/exclusions/21originalpartials/LFS/map unchanged. All artifacts
local/localCPU, no push/publish/contact/cloud/provision/reset. GoalACTIVEtoabout1%,
finish/checkpoint reserve. No language/key/sound/meaning/decipherment established.
''';io.local(draft).open('xb').write(text.encode())
tags=['OP_E972_'+s+'_v1'for s in ['registration','code_preparation','stage_preparation','qualification_preparation','build','qualification','launch_gate','authorize_call','final','reading_prepare','reading_return']]+['OP_E972_stage_preparation_v2','OP_E972_outer_qualification_v2','OP_E972_freeze_v2']
for tag in tags:io.guard(tag)
io.write('data/metadata/E972_closure_plan.json',dict(utc=io.now(),guard_tags=tags,expected_projection_metadata={k:p[k]for k in ['representation','full_representation_scalars','serialized_return_bytes','window_scalars','unread_remainder_scalars','selected_URL','prediction_pass','full_representation_UTF8_SHA256']},scope_description='One documentary-lead project query; no eligible proposed-path literal, not empty source or artifact absence',qualified_discovery_facts=['Search returned bibliographic snippets but no frozen eligible pointer; no artifact/key/answer admission.','Distinct2024key-instructions title observed as a bibliographic assertion only; no excluded source or unread tail opening.'],report_path='reports/E972_MAXIMILIAN_LOCATOR_NEGATIVE_REPORT.md',report_draft=draft,previous_latest_id='E971',closed_scopes=272,latest_state_text='''## Latest E972 — documentary query has content but no eligible path literal

P0PASS/NO_CANDIDATE_IN_REGISTERED_WINDOW/False. ONE MaximilianIIcipherkeyquery
at documentedDECRYPTdomain; STRING13712/first8000read/tail5712CLOSED;0eligible
URLs/selectedNone. No artifact/key/answer admission, NOTemptysearch/workabsence.
reports/E972_MAXIMILIAN_LOCATOR_NEGATIVE_REPORT.md. Qualified outerv2fixes stale
ownedpositivefixture; originalv1failure retained. All actualactors/controller0.
Genericknowncipherprojectqueries STOPwithout new concrete documentary pointer.
''',next_state_text='''## Immediate next

Consider separate exact-title bibliographic identity for the distinct2024
Cipher Key Instructions in Early Modern Europe: Analysis and Text Edition
title observed inside E972readwindow. History/manual review and new registration
required; title/year are source assertions, not contents or complete algorithm.
No excludedMaximilianDOIfollow/grammarrepair/oldtail or genericknowncipherquery.
Nativefeature admission and oldclosedscope limits unchanged. Continue about1%
target with finish/checkpoint/localcommit reserve.
''',closure_note='E972 CLOSED single documentary control query/P0PASS/locatorFalse; contentreturned13712/8000read/5712tailCLOSED/0eligibleURLs. No artifact/native admission;272closed/21originalpartials/no decipherment.'))
print('E972 bounded nonpass closure prepared; actual returned content acknowledged, excluded links/tail not opened.')
