# E984 — Fixed literal alignment of two historical exports

## Plain-language explanation

**Question.** Do these two already cached representations have a unique best
character alignment under a fixed edit model?

**Approach.** Preserve every original decoded character and line ending. Compare
independent exact row/anti-diagonal computations with fixed insertion, deletion
and substitution costs. Keep a path count capped at two.

**Findings.** The exact unit-cost edit distance is 1806. There are at least two optimal transition paths. The registered unique-alignment prediction is False.

**Limitations.** An edit path relates Unicode positions, not original ink or
known abbreviation expansions. Multiple optimal paths prevent choosing a unique
correspondence from this score alone. A unique path would still not establish
physical, linguistic or historical truth. Two exports of one work are correlated
representations. They are reused DEVELOPMENT data and retain chronology,
cleaning, boundary and rights limits. No native text or holdout was used.

**Next step.** Preserve ambiguity and use documentary/physical alignment evidence
before learning expansion rules. Do not choose a preferred tied path, change
costs, widen a failed computation bound or treat this as a manuscript reading.

## Exact interpretation and preservation

Primary prediction tests uniqueness under the registered literal model only.
The saturated count2 means at least two, never exactly two or two meanings.
The count aggregates optimal paths with saturation; individual paths are not
recovered or retained. No preferred alignment or raw historical text appears
in these summaries. Original scalar/line-ending
policies remain unchanged; no casefold/normalization/spacing or prefix trimming.
The heuristic witness in B supplies an upper bound only, never its distance
answer. Shared recurrence/UTF8/hash/OS/runtime remain limitations; independent
programs are not independent documentary witnesses or outside scholarly review.

Raw inputs remain in the ignored local E004a cache, pinned by source spec and
local-input bindings. They are not forced into Git or copied into tracked outputs;
clone availability/redistribution rights are not claimed. Reproduction requires
those existing cached sources. Source code or new external resources are not run.

No manuscript language/key/cipherfamily/meaning, physical abbreviation, causal
comparison or decipherment is established. Preserve all25originalpartials,
E981coverageFalse/E982opaque-only result/E983partial, closed native holdouts,
split/exposure logs, LFS/map, prior protocols/results/checksums and witnesses.
All artifacts local, no push/publication/contact/provision/reset. Goal ACTIVE
toward about1%remaining, reserving completion/checkpoint/local commit.

## Frozen inputs and checks

Actual P0 PASS_SCOPED_PROVENANCE; P1 MULTIPLE_LITERAL_OPTIMAL_EDIT_PATHS; prediction False.
Original final SHA256 f16283aee5ce6800763796409a9bdfcafe317db9233bae8e398cdc7788e40009.
3969 exhaustive owned binary pairs and 32 frame/contract cases passed, plus report/runtime/process controls.

Corpora/Historical_texts/Casebook_diplomatic: 14937bytes; SHA256 5ccd73ac3336273cfcc1696038a34e02420c170075064745b83e1ecb9b7eb836; foreign Gitblob 71eff6a155162d49ab0c0dd2260127de721b707b.

Corpora/Historical_texts/Casebook_norm: 15227bytes; SHA256 818f399773c29b13f5f05ac816c51fb9599a3011afd24ad358594dda17ad0961; foreign Gitblob ffcd583be3c71269aa71db4fde7f2036bba71825.

Both actor diagnostics and explicit B upper-bound opcodes are saved without source characters. The original aggregate human summary was complete and its exact tool return is retained. No source/version/cost/band rescue or raw-cache tracking change.
