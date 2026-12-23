def render(a):
 p=a['projection'];text='''# E1003 — Character-control repository identity metadata

## Plain-language explanation

**Question.** Can two fixed metadata endpoints report the proposed repository
identity and a commit object for its literal master branch?

**Approach.** Make one no-redirect attempt at each registered endpoint. Retain
the client headers, complete or partial bytes, and error receipts. Two separate
readers verify source frames, hashes, headers, strict JSON and selected metadata.
No linked object, file contents, README tail, dataset, image or code is opened.

**Findings.** '''
 if p is None or a['prediction_pass']is None:text+='The joint identity/reference question is unassessed. An unavailable or refused response is not an empty repository, absent commit or negative dataset result.'
 else:
  text+='The registered reported-identity condition is '+str(a['prediction_pass'])+'. The exact repository name, branch reference and reported commit identifier are retained below. These are provider metadata assertions, not verified file contents.'
 text+='''

**Limitations.** A reported commit identifier is a potential immutable target;
it does not verify any archive, file, creator, date, drawer, stroke or physical
unit. The branch endpoint itself is mutable. This observation does not
retroactively pin E1002's earlier managed README to this commit. Both sources
retain their separate times, hashes and uncertainty. License metadata, including
null or NOASSERTION, is a designation or unknown, not permission or a legal
conclusion. A default-branch difference must remain visible; it does not justify
substituting another branch. Foreign Git IDs are not mapped through this local
repository's historical commit migration.

Client headers and TLS/network libraries do not provide a complete wire trace,
server/backend attestation, universal request/retry count or independent
documentary corroboration. Both readers share one source pair, runtime,
serialization and observer. Source body/private-error prose stays unlisted.

**Next step.** Preserve the exact metadata outcome and all failed/unknown states.
Only a separately registered immutable-object inventory could identify a future
source target; no linked request or file acquisition follows automatically.
Do not retry, change clients/TLS/hosts/paths/branches, infer rights, or promote
E1002task assertions into physical or native evidence.

## Qualification and preservation

Owned transport fixtures cover complete/unavailable/no-follow/header/partial/
length/overcap/close-error cases and source-process termination. Source admission
and body interpretation have separate implementations. Both-position process
faults and complete-metadata missing/mutation/disagreement checks passed.

The original transport version's potential overheader prefix loss was corrected
prospectively before source, with full old code and PASSqualification retained.
The v2overheader fixture failed by wrongly requiring MIME interpretation after
the header-size refusal; v3corrected that fixture with acquisition unchanged.
A preparation note's claimed17preserved v2fixture folders was corrected
additively to the measured14. Initial reader AST syntax failure was repaired
before imports/source, with broken originals retained; its original tool return
was not retained locally and is not reconstructed. None used actual input.

The source-provenance helper was appended to the existing IO module after
transport qualification. Its exact old prefix was recovered by the qualified
SHA256, and unchanged old AST nodes checked. New pre-source entry/gate probes
refuse without a freeze or source marker; this is not a claim that an old missing
original scientific result was backfilled. All versions/failures remain.

Whole responses remain exposed DEVELOPMENT/conservatively quarantined;
native-example membership NOT_VERIFIED. No deliberately requested native or
protected entity, dataset, pixel, label, feature/statistic/model fit, calibration,
physical/H012or corpus admission. Preserve all raw bytes/checksums, uncertainty,
separate witnesses,27originalpartials/absences, split/exposure/exclusions/LFS/map.
All artifacts/TEMP local; no push/publication/contact/cloud/install/reset. No
native language, key, meaning, cipher family or decipherment is established.
'''
 return text
