# E1005 — Pinned tree inventory and internal Git object consistency

22 October 2026 UTC. Register before implementation/request.

## Plain-language question and predictions

Can one complete tree listing reproduce its own reported directory object
hashes and identify concrete background-archive candidates? A filename is not
proof of an archive, image, stroke, rights, data role or physical unit.

PRIMARY forecast True: returned root ID matches the requested tree and EVERY
directory, including root, recomputes to its reported Git SHA1 under the frozen
UTF8/path/mode interpretation below. A complete framed listing with digest/root
identity mismatch gives False. Unavailable/header/JSON/schema/parent-closure/
truncated/cap/process/reader disagreement gives None, never zero nodes or False.

SECONDARY forecast True: each exact case-sensitive basename
images_background.zip and strokes_background.zip has exactly one reported
ordinary blob match with positive reported size in the full listing, and the
primary consistency check passes. Retain every match, no first-choice ranking,
path/case/name repair or ambiguity reduction. No match means absence from this
literal listing only. Reported size is NOT part of a Git tree object's hash;
its accuracy and actual file format/content remain unverified.

## Evidence, source history and sole request

E1004reports tree decc3b9b7c5ce9a99656127519e1ebec912a4904 from reported commit
057f034baf2ecb8530bc5710e5a23584d2a519cc. This is a source metadata link, not a
raw commit verification or a retroactive E1002README pin. E1002's visible window
names the two background archives and describes paired image/stroke data and
nonuniform sampling; those task assertions and all physical/native limitations
remain. E977qualified tree framing/parent metadata without hashing object payloads.

Exact tree URL history lookup reports UNKNOWN_IN_INDEX_COVERAGE/no matches.
Manually review E1002/E1003/E1004and E977reports/exposures and relevant registries.
Index/name scans cannot prove firstuse, independence, pristine source or absence
from closed unshown material. The unrequested tree-with-commit-ID proposal stays
unregistered/unrequested; this literal URI uses the newly reported TREE ID.

One ordinary verifiedTLS NoRedirect GET only:
https://api.github.com/repos/brendenlake/omniglot/git/trees/decc3b9b7c5ce9a99656127519e1ebec912a4904?recursive=1

Same qualified bounded E1004request component:10s timeout, identity encoding,
JSONAccept, same UserAgent; raw/header admission1MiB, bodyread1MiB+1. Preserve
complete/partial client bytes and private receipts, whole oversized headers,
all checksums and uncertainty. No retry/redirect/alternate client/TLS/host/path/
branch/query, parent/child/blob/README/license/code/archive/image/stroke/label,
native/protected entity, account/contact or source-code execution. No provider
evaluation archive/member body. Logical calls/client headers are not wire traces.

## Separate framing and exact tree computation

Reuse independently qualified packet/header/strictJSON and E977tree validators
with explicit new namespace. Freeze/verify unchanged component AST where reused.
Require complete nontruncated root/tree JSON, <=4096nodes, exact unique paths,
declared mode/type and lower40hex IDs/URLs, explicit size types where present,
all parent directory entries. Preserve source strings, case, Unicode and sizes;
no normalization, witness merge, payload request or field disappearance.

Interpret API path strings as their exact UTF8bytes for this computation.
For EVERY directory, construct its direct-child Git tree payload:
ASCII canonical octal mode, SPACE, exact UTF8basename, NUL,20raw reported child
object-ID bytes. API040000 becomes Gitpayload40000 explicitly; other admitted
modes100644/100755/120000/160000 follow their Gitencoding. Preserve raw modes
separately. Git ordering compares UTF8names with a conceptual trailing slash
for directories. Hash b'tree '+ASCII byte length+NUL+payload using SHA1.

Use REPORTED child IDs in each local check; do not replace a mismatching child
ID with a computed value or repair/propagate a preferred tree. Checking root
alone is insufficient: descendants may fail while root still matches. Auses
direct parent grouping/byte sort; Buses independent per-directory collection
and explicit Git comparator. Check all directory digests. This establishes
internal metadata consistency under the interpretation, not blob availability,
file bytes/sizes, authorship/date/signature, source authority or native truth.

Retain complete source-order node metadata and directory certificates in
separate full canonical ledgers per witness. Each logical ledger<=4MiB;
require full byte/hash/row/CRC/EOF agreement before a scientific result. Retain
root payload bytes separately. Report complete node/type/directory counts,
duplicate object references without treating them as independent observations,
root identities, total mismatch count and all matches for the two exact
basenames. Max20matches per basename; beyond scope is None, no shorter selection.
Only ordinary modes100644/100755qualify; symlinks/submodules never followed.
Names/Git IDs do not verify ZIPformat or distinguish LFS pointer from content.

## Qualification and limits

Owned empty/nested trees, shuffled input, directory/file prefix ordering,
Unicode NFC-distinct names, duplicate object references, symlink/gitlink modes,
root mismatch, deep-descendant mismatch with matching root, size-only changes,
missing parents, malformed/truncated/duplicate/type/strictJSON and ledger caps.
Compare both serializers against Git mktree --missing -z in an OWNED bare oracle
repository under tmp/E1005_git_oracle_v1; no main-repository object/ref mutation,
network, source blobs or source code. Empty templates, fixed local path, no delete.
Record oracle outputs and count/cache storage. Size-only changes must leave tree
hashes unchanged. Qualify metadata/state/ledger missing/mutation/disagreement and
both-position failure/deadline; reuse unchanged qualified process primitives.

Register/localcommit, qualification, immutable config/code/source/limits freeze,
localreleasecommit/complete byte verification, completed exclusive intent, sole
source call, both actors, one<=4096ASCII authored aggregate/target-metadata view
with original tool return retained before display, then report/closure. Do not
display all nodes, payloads, author/source prose, source code or unselected names.
Truncation consumes original view as partial; no rerender/window/cap rescue.

Source50s kill/wait, metadata actors20s each; expected short CPU/source seconds.
<=64MiB new artifacts/caches including16MiBreserve and owned Git oracle. All
artifacts/TEMP projectlocal. No Azure/GPU/install need. Whole returned metadata
is DEVELOPMENT/conservatively quarantined, native-example membership NOT_VERIFIED;
no pristine/zero-incidental-exposure assertion. Counts are engineering metadata,
not protected text/image statistics or feature design. No data/rights/corpus/
physical/H012/native admission or role assignment follows.

Preserve raw/checksums/separate witnesses/frozen versions/uncertainty,27original
partials/absences,47/28/26splits/exposures/exclusions, LFS and local commit map;
foreign IDs stay separate. New report has question/approach/findings/limitations/
next step in plain language; update state/session/seal/checkpoint/localcommit.
No push/publish/contact/cloud/reset. No language, cipher family, key, meaning
or decipherment is established. Any archive or license intake needs new history,
input-role/uncertainty/rights review and registration before acquisition.
