# E732 — Fixed joining rules agree with some supplied annotations

16 October 2026. COMPLETE; fixed consistency grid CLOSED. P1–P3 pass in the
registered scope. This is **not historical ground-truth accuracy**, language
identification or Voynich decipherment. E731 stays NOT_READY and unchanged.

## Plain-language explanation

**Question.** If we give the program the corpus provider's proposed word
forms, can an independently fixed set of joining rules produce the provider's
written text?

**Approach.** We kept every existing TRAIN block and its uncertainty labels.
We used the same conservative spelling conversion as before. For convertible
blocks, an exact program counted all allowed rule choices that match the text.
It also checked one fixed control that changes the first sound of each target.

**Findings.** Of 466 convertible blocks whose input and written sound streams
differ, 147 fit the fixed rules and 319 do not. All 466 contain at least one
flagged token, so these are uncertain supplied analyses. None of the artificial
first-sound controls fit. All counts and 207 example rule paths, including
unchanged blocks, passed a separate checker.

**Significance.** The independently documented rules have real agreement with
part of the supplied material; we did not fit those rules to these examples.
They also leave much unexplained. This is a useful mechanism control, not a
reading of an unknown script: the program was given the sounds, words and
their boundaries.

**Limits.** The provider may have reconstructed some words. Our relation is
a limited part of the source software. The negative controls may be easy to
reject because most joining changes occur near word boundaries. Zero matches
for that one control class is not a general false-positive rate or proof that
a matched interpretation is correct.

**Next step.** Freeze this result. Diagnose which failures contradict parts
of the words that every allowed rule path must preserve, and whether simple
unchanged-prefix constraints already explain the negative controls. Do not
repair rules or interpret the 147 matches as a language discovery.

## Scope and distinction from E731

E731 required a complete, unflagged changed block and found none. It remains
closed. E732 was separately registered after LR104, with the narrower question
of **consistency with supplied annotations**, including uncertain flag-present
strata. It did not turn those annotations into verified historical word forms,
modify E731's labels, or compute natural-language prediction accuracy.

All 2743 E723 outer tokens remain in all 534 accepted external TRAIN blocks.
Four incomplete blocks and four literal-input conversion failures were not
scored. The other 526 were convertible. No source, dictionary, protected text,
native image or linguistic rule was added. Original data and tokenization remain
unchanged; supplied components and parent forms were converted separately.

## Fixed relation and controls

The relation uses every E730 source-derived compact triple, with literal
strings still retained, plus optional identity. For each supplied word it
consumes a prior prefix and selected outgoing suffix without overlap, emits
the retained middle plus replacement, and passes the next prefix forward.
Empty right input is explicitly allowed internally and finally; final nonempty
right input is forbidden. E727's more restricted grammar was not edited.

This is a fixed-word-sequence relation, not the original Rust runtime or full
Vidyut splitter. Special pronoun/final-visarga cases outside the generator,
morphological validation, dictionary lookup and ranking are absent. The source
[documents its generator and broader splitter separately](https://github.com/ambuda-org/vidyut/tree/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-sandhi).

Forward dynamic programming counts labelled rule derivations exactly, with
separate source-only, target-matching and negative-matching queries. Source-only
counts are not distinct output counts or probabilities. A positive match
returns one complete rule/emission path and the exact total, without claiming
the returned example is unique. State/edge exhaustion would return a null count;
none of the natural queries was censored.

The fixed negative rotates the first basic sound to the next unit in the
registered sound order, keeping unit length and markers unchanged. There is
one such control per convertible target, with no search for alternatives.
It is an artificial selectivity probe, not a plausible alternate translation,
natural-language error rate or unknown-key benchmark.

## Complete results

| Source annotation stratum | Ready blocks | Identity | Changed | Compatible identity | Compatible changed |
|---|---:|---:|---:|---:|---:|
| All complete/unflagged, exact source layer | 29 | 29 | 0 | 29 | 0 |
| Complete/flag present, exact source layer | 485 | 29 | 456 | 29 | 147 |
| Complete/flag present, source-layer mismatch | 12 | 2 | 10 | 2 | 0 |
| Total ready | 526 | 60 | 466 | 60 | 147 |

Additional retained dispositions: four incomplete blocks and four input-conversion
failures, giving all 534 blocks. Exact versus mismatching source layers remain
separate; FORM was never replaced by a comment reconstruction. Flag presence
means at least one flagged token in a block; it does not imply every word in
that block is flagged or independently establish the flag's contract.

Actual matching among changed blocks is 147/466. The same 466-block uncensored
paired population has 0 negative matches. All 526 negative targets were defined
and unmatched. The 319 incompatible changed blocks remain failures of this
restricted annotation-consistency relation; they do not exclude Sanskrit,
joining mechanisms generally, or an Indic hypothesis for Voynich.

Five compatible blocks have multiple labelled rule derivations, with a maximum
of four matching derivations. Across source-only queries, 423 blocks have more
than one allowed derivation; the largest count is 7782220156096217088. These
are choices of rules for an already supplied word sequence, not counts of
distinct word sequences, meanings or translations.

## Correctness and remaining uncertainty

All 38 scientific fixtures pass. The independent verifier imports neither the
producer relation nor its block/lexer helpers. It rechecks every source-bound
conversion, population/stratum gate, negative definition and witness. Its
backward memoized recurrence independently matches all 1578 source-only,
actual and negative exact counts. All 29 E731-ready identity blocks retain
identical conversions and old dispositions. P1 passes after audit; P2 and P3
pass as registered. Qualification CPU time was about 2.970 seconds, excluding
guard startup; the independent audit also finished locally. No disk events.

The exact reconstruction-key/version contract, absence-of-flag guarantee and
historical accuracy remain unresolved. Supplied word forms/boundaries and QA
availability are oracles, partly written-derived. Some source generation may
use corpus-wide information; this experiment trained no dictionary/prior from
that information and makes no claim of independent held-out generalization.

The frozen first-sound negatives may exploit a simple relation invariant.
Their failure should be explained before stronger selectivity is claimed.
One separately registered frozen diagnostic is justified; no rule/threshold/
conversion/refit or larger generic demonstration grid is justified by this run.
No long run, GPU, Azure, install, publication, reset or decipherment claim.
