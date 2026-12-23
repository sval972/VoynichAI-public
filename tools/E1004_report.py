def render(a):
 p=a['projection'];text='''# E1004 — Pinned commit-to-tree metadata link

## Plain-language explanation

**Question.** Does the reported commit return matching identity metadata and a
same-repository tree object reference for a future inventory?

**Approach.** Make one fixed no-redirect request, retain all available client
bytes/receipts, and use separate strict packet/header/JSON/field interpreters.
Inspect only the commit and tree identifiers/URLs. No returned link is opened;
author, message, parent and signature content is not projected or interpreted.

**Findings.** '''
 if p is None or a['prediction_pass']is None:text+='The commit/tree metadata question is unassessed. Missing or refused evidence is not an empty commit, absent tree or negative dataset result.'
 else:text+='The registered reported-identity condition is '+str(a['prediction_pass'])+'. Exact reported identifiers and equality checks are retained below. They are provider metadata assertions.'
 text+='''

**Limitations.** Matching API metadata is not a cryptographic verification of
raw Gitcommit bytes, tree contents, blobs, authorship/date, signature, archive,
image, stroke, data roles or physical units. It does not pin E1002's earlier
managed README observation retroactively. The immutable request target and
reported child identity remain separate from file-byte and scholarly truth.
Foreign Git IDs are not processed with this project's local commit-migration map.

Readers share provider provenance, runtime, serializer and observer. Reused
qualified transport/process/header functions are disclosed; new namespace and
single-slot checks do not create independent historical witnesses. Client
headers/logical calls are not full wire/network/backend attestations. Unselected
source metadata is exposed DEVELOPMENT, not pristine or zero-I/O material.

**Next step.** If a usable tree reference is reported, separately history-check
and register that literal tree URL before any inventory. Do not follow it
automatically, retry, change paths/clients/hosts/branches, reopen README tail,
download data or infer file format, permission, physical/native/H012readiness.
Preserve false and unknown outcomes without a rescue route.

## Preservation and research scope

The earlier tree-endpoint-with-commit-ID proposal received only a local history
lookup: it was unregistered and unrequested, not a failed or completed experiment.
Raw sources, exact checksums, distinct observations and witnesses, frozen
versions,27originalpartials/absences, native47/28/26roles/exclusions/exposures,
LFS and commit mapping remain. Whole response conservatively quarantined;
native-example membership NOT_VERIFIED. No native/protected body, pixels,
features/statistics/model fit, calibration, corpus/physical control or role
admission. All artifacts/TEMP local; no push/publication/contact/cloud/install/
reset. No native language, key, meaning, cipher family or decipherment exists.
'''
 return text
