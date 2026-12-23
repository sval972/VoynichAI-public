# E701 — Bounded key search that considers missing spaces

## Plain-language explanation

**Question.** Can the search use a model that considers possible word breaks,
while keeping its calculations and uncertainty checkable?

**Approach.** We kept the qualified letter-key moves and fixed search schedule,
but scored each proposed text by adding probabilities across possible spaces.
An independent two-state matrix calculation checked the scores and replayed
every decision. Conservative probability bounds compare the retained keys;
overlapping bounds remain unresolved.

**Findings.** All arithmetic/replay checks pass. In512 tiny synthetic optimization
cases, the search finds the exhaustive best score in511 and misses it in one.
That miss stays in the record. All exact best retained keys remain in the
reported possible-best set, so uncertainty is not removed by rounding.

**Limits.** These are artificial optimization checks, not a cipher success rate.
The search can miss better keys, and the language model can prefer wrong text.
A single best retained key is not proof of a unique decipherment. No actual
medical or native passage was searched in this qualification.

**Next step.** Register new longer known-source passages, compare both frozen
objectives under the same bounded proposal schedule, then independently verify
the outcomes. Do not retry earlier passages or tune the models to their errors.

## Fixed contract

[Protocol](../experiments/E701_SPACE_AWARE_SEARCH_QUALIFICATION_PROTOCOL.md).
Unanchored injective one-letter observed maps, explicit alphabet with unused
letters retained, no unobserved cipher padding or word dictionary. E696's
qualified key representation, initialization, moves, RNG and5→0.05 temperature
schedule are reused. A coin is consumed on every proposal; the prospective
1e-10 floating-zero/improvement policy is unchanged.

The new objective recomputes E698V3 missing-space log mass for each proposed
full text. Initial and improving candidates receive fixed256-bit E699 bounds.
After deduplicating observed keys, maximum retained lower endpoint defines a
threshold: every key whose upper endpoint reaches that threshold remains a
possible best retained key. Disjoint bounds can prove a single retained winner;
overlap is never called equality. Global optimality/uniqueness stay unproved.

## Independent matrix representation

After a letter, hidden state0 means the context is previousletter/currentletter;
state1 means SPACE/currentletter. For the next letter c, each row has transitions
P(c|context) without a gap and P(SPACE|context)P(c|previousletter,SPACE) with one.
First-letter BOS/BOS initialization and a final EOS vector complete the mass.
Positive two-state weights are normalized per step and their log scales summed.
This independent implementation imports no producer boundaryDP or prior.

It agrees with all1,024 E698 finite exact masses and uniform lengths64/4,096
at the original1e-10 tolerance. Maximum observed finite log discrepancy1.42e-14.

## Qualification and audit

Twenty-seven focused fixtures pass. New seed701 cases cover512 synthetic
models/opaque streams, alphabets2..4 and1..3 observed units. Every legal key and
every possible internal space placement is enumerated independently. Each
heuristic run uses three restarts×120 proposals.

| Check | Count |
|---|---:|
| Exhaustive observed keys | 3,694 |
| Explicit spaced renderings | 220,682 |
| Independently replayed proposals | 184,320 |
| Exhaustive optimum found | 511 cases |
| Exhaustive optimum missed | 1 case |

Independent replay checks initialization, RNG draws, move legality, every score
change/acceptance, retained keys, every probability bound and possible-best set.
Maximum log-delta discrepancy7.11e-15. Every exact best retained key is present
in the conservative frontier; any single retained winner is correct among the
retained keys. This does not imply all visited or all possible keys were retained.

The separate saved-output auditor rebuilds synthetic count tables, enumerates
Cartesian injective maps and gap subsets, replays every proposal, checks the
511/1 result and preserves the miss. No producer search or boundaryDP import.

Qualification,
independent audit,
preserved miss.

Fixed synthetic timing probes of100fullscore calls take about0.23seconds for
256letters and0.93seconds for1,024letters locally. These are preparation timings,
not a benchmark or accuracy result. They may guide a separately registered
budget before new source values are parsed. All models/parameters stay fixed.

All guards physically clean. No actual-source training/search, native/protected
exposure, data acquisition, GPU, Azure, image, contact, publication or reset.
This is qualified infrastructure, not evidence for a manuscript language.
