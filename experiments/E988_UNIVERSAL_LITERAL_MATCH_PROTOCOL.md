_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E988 — Literal matches shared by every minimum-cost alignment

22October2026 UTC. Register before implementation or new source computation.

## Plain-language question

E984proved that the cleaned Casebook pair has several equally cheap character
alignments. Does that ambiguity affect every correspondence, or does a majority
of the shorter file still have the same exact match in every optimum? We will
calculate only correspondences common to ALL optimal paths, never choose one
path. A stable literal match still does not establish editorial or physical
abbreviation truth. This is a representation-uncertainty certificate, not a
decoder, abbreviation model, language comparison or control-corpus admission.

## Fixed evidence and exclusions

Reuse exactly E984's cached diplomatic/normalized inputs and orientation, from
data/metadata/comparison_selected_manifest.json. Their pins are:

- diplomatic14937bytes /14647scalars, SHA256
  5ccd73ac3336273cfcc1696038a34e02420c170075064745b83e1ecb9b7eb836,
  Gitblob71eff6a155162d49ab0c0dd2260127de721b707b;
- normalized15227bytes /15196scalars, SHA256
  818f399773c29b13f5f05ac816c51fb9599a3011afd24ad358594dda17ad0961,
  Gitblobffcd583be3c71269aa71db4fde7f2036bba71825.

E984original final SHA256
f16283aee5ce6800763796409a9bdfcafe317db9233bae8e398cdc7788e40009
reports exact distance1806, path count saturated2(at least2), one LF in each
file. That result stays frozen/False. Preserve every original Unicode scalar,
case, combining mark, whitespace and terminator; no trim or tokenization.
Fixed costs remain match0, substitution/deletion/insertion1. No transposition,
changed costs, preferred tie, new version, E984rerun/result replacement or
post-result enlargement. The new object is the intersection of optimal paths.

E004a/E004b and E984machine exposures mean reused DEVELOPMENT/potentially
pretrained sources, not fresh independent witnesses. Existing E984source-history
lookups and manual E004areview govern; no source request or human text/page
reading here. Raw cache/rights limits unchanged, not release tracked or promised
clone-available. E985outside-window code stays closed. E986metadata does not
resolve input roles. E987both exact original candidates returned transport
errors/no body; that route stays closed/no retry or substitute. E018–E020failed
translation/support gates remain failed. No unavailable original pair is inferred.

## Exact mathematical certificate

Grid vertex(i,j)means i diplomatic and j normalized scalars consumed. Rank=i+j.
All edges increase rank by1(deletion/insertion)or2(diagonal match/substitution).
Let F/G be shortest prefix/suffix costs. An edge u->v belongs to at least one
optimal path iff F(u)+cost(u,v)+G(v)=D. Retain ALL such edges, not a traceback.

Every full path crosses each half-integer rank cut exactly once. An optimal edge
is used by every full optimal path iff it is the sole optimal edge crossing at
least one cut in its rank interval. Forward implication: all other edges on any
path occur entirely before its start or after its end, so no other optimal edge
can cross a cut strictly within it. Reverse implication: every path must cross
the sole edge. This relies on strict rank increase and every inventoried edge
belonging to a full optimal path, not just a reachable prefix.

A independently builds row-banded F/G tables and range-adds optimal-edge counts
and exact integer IDs across cuts; count1identifies its unique edge. B independently
builds anti-diagonal F/G tables, sweeps cuts with current unit/diagonal edges plus
surviving previous-rank diagonals, and identifies singleton crossing sets. No
probabilistic fingerprints, modular path counts or tie-selected approximation.
Each reconstructs its own sorted universal exact-match coordinate pairs(i,j)
with equal original scalars. Compare complete coordinate byte files and SHA256,
counts, distance and saturated2path count; matrices/layouts are internal and
need not be byte-identical. Shared mathematics, inputs/UTF8/hash/runtime/OS are
explicit limits on independence. Exact coordinate identity is not semantic truth.

The prior exact D=1806is fixed as certificate bound and must be recovered at the
sink. Any complete path of cost<=D satisfies
abs(j-i)+abs((m-n)-(j-i))<=D at every vertex. Therefore use its exact integer
interval ceil(((m-n)-D)/2)<=j-i<=floor(((m-n)+D)/2). This contains every optimal
path, including a hypothetical lower-cost path; it cannot turn a larger
distance into1806. Inconsistent endpoint/distance/path-count evidence refuses,
never tunes D/band/cost. Both derive geometry independently and check exhaustive
owned full-grid oracles before actual input. Distances>Dare safely saturatedD+1.

PRIMARYTrue iff complete independent agreement yields at least half the shorter
file's positions as universal exact matches:2*universal_match_count>=min(n,m).
False for complete below-half result. None for source/contract/cell-cap/deadline/
because ambiguity extent is unknown. The one-half threshold asks a literal
majority question only; it is not calibrated physical/linguistic support.
Report exact numerator/denominator, not a rounded threshold comparison. Include
all original positions, including LF; no post-result character exclusions.
No optimal path is selected, no changed span is called an abbreviation, and
no scalar or coordinate becomes a native feature or training anchor.

## Bounds, artifacts and correctness

Per actor<=30000000band cells before allocation; larger geometry=>CENSORED/None,
not lack of invariant matches. Two uint16distance tables per actor; fixed
little-endian output with shape/row-or-diagonal geometry descriptors. Scope
256MiB with16MiBreserve; matrices/coordinate bytes in separate ignored local
data/raw/comparisons/lindemann_bowern/E988/{producer,reference}roots, never raw
source copies or release tracked. Private numerical artifacts hash-bound with
local-only/rights/clone limitations. Aggregate tracked outputs contain no source
characters, raw text or human coordinate listing. No networking, new corpus,
native/holdout input, model, entropy or historical execution/physical claim.

Qualify full unbanded exhaustive owned binary strings through length4(at least
961pairs)using explicit all-optimal-path enumeration/intersection, independently
of the cut theorem. Hand controls cover empty/equal/insert/delete/substitute,
repetitions with zero invariant matches, localized ambiguity, Unicode/combining/
NUL/CRLF, diagonal rank skips, exact/incorrect D, too-small cell cap, swapped
orientation and serialization identities. Test known-positive/negative/censored/
refusal summaries, source pins/strict UTF8, fresh immutable outer, both-position
failure/missing/deadline, real disagreement, private-output separation/no overwrite,
report branches and actual owned4096ASCII display before source. Preserve failed
owned runs/editions; no source-derived fixture or threshold revision.

Expected actual local CPU5–12minutes, each actor<=420s/controller<=960s,
peak actor memory<=512MiBestimate and private disk<=240MiB. Notify before this
machine-bound run. Actors run sequentially; no GPU/cloud. Each actor leaves
immutable files/terminal receipts; interruption preserves partials and ends
children, no restart/rescue of an original active scope. Safe checkpoint/local
commit before allowance stop. All TEMP/cache/artifacts stay projectlocal.

Local registration commit, OP007stages after manifest, owned correctness,
freeze/local release commit/terminal launch, sole actual certificate computation,
one common<=4096ASCII aggregate view with exact original return retained,
plain-language report/exposure/state/session/seal/local commit. Any original
view truncation/partial stays honest/no rerender/shortening/omitted peek. No
human documentary-note requirement or missing-document closure assumption.
Preserve287closed/25originalpartials, E901/E933technical nonpasses, frozen
failures/conditional absences/rawchecksums/separate witnesses/uncertainty,
47TRAIN28VAL26FINALclosed holdouts/splits/exposure logs, LFS/map and unrelated
work. Structural fit is not translation; no language/key/cipher/meaning or
decipherment established. Goal ACTIVE/about1%remaining/latest86%; reserve finish.
No push/publication/contact/cloud/provision/reset redemption.
