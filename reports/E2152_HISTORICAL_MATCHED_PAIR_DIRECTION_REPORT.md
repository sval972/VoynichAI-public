_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2152 — Documented expansions move the direction score and its reversal component in opposite ways

## In plain language

A readable medieval edition records which abbreviations
were expanded. We compared the same words before and
after those documented edits, keeping the word length
fixed. Both prediction models had the same pair
frequencies and learned from the same other pages.
They differed in whether they could learn extra
preferences about the direction of triples.

After expansion, the directed fit's overall advantage
increased slightly. When we split that score into its
parts, the part that changes sign on reversal fell.
The part unchanged by reversal rose by a little more.
For the smaller set of words whose first and last
signs stayed identical, the parts moved in the same
opposing directions and the net change stayed open.

This demonstrates that an actual editorial change
can alter the matched-pair score. It also shows why
one directional model's predictive gain is insufficient
to infer the direction of the underlying writing
process. Next compare two Voynich spelling mechanisms
that agree exactly through three fragments and differ
in whether a spelling profile persists through a word.

## Frozen evidence

**POSITIVE** primary at common asymmetric pair
probabilities. The primary was 2,189 edited words in
123 original page events. The exact single-end
companion includes 558 words in 117 events and leaves
the net effect open. There were 25,839 noninitial
slots, 2,575 treated, 382 edited but too short,
four with an outside literal and 23,264 untreated.
The original 59,158 accepted and 4,068 excluded rows
and all width-changing marks retain their disposition.

| Expanded minus written | Edited | Stable first and last codepoint |
| --- | --- | --- |
| Directed minus symmetric core, asymmetric pairs | +0.03636 [+0.00652, +0.06909], POSITIVE | −0.04462 [−0.13928, +0.03718], OPEN |
| Directed minus symmetric core, symmetric pairs | +0.10228 [+0.07051, +0.13615], POSITIVE | +0.02406 [−0.07538, +0.12041], OPEN |
| Asymmetric minus symmetric pair-budget effect | −0.06593 [−0.07483, −0.05631], NEGATIVE | −0.06868 [−0.09769, −0.04030], NEGATIVE |
| Part that changes sign under reversal | −0.25246 [−0.30351, −0.19774], NEGATIVE | −0.73599 [−0.90133, −0.56728], NEGATIVE |
| Part unchanged under reversal | +0.28882 [+0.24417, +0.33348], POSITIVE | +0.69136 [+0.55943, +0.81486], POSITIVE |
| Symmetric core minus pair product | −0.04972 [−0.10293, +0.00372], OPEN | +0.18457 [+0.03029, +0.33922], POSITIVE |

Equal-page-event bits per treated word and 2,000
fixed-score resamples. The main relative gain was
+.24615 written and +.28251 expanded. Its deletion
range is [+.03221, +.04108] bits. The reversal-odd
and even shifts sum to the primary shift in each
panel. The symmetric pair budget strengthens the
main upward shift. The smaller stable-end panel
keeps the two opposite components and changes the
core-over-pair comparison to positive. Companion
results leave the registered overall verdict intact.

E2099's older extra next-sign history score declined
after the intervention. In E2152 the net
directional-versus-core contrast increases and its
reversal-odd part declines. The studies use different
fitted rulers and scored cohorts. Their differences
cannot establish that a single modeling constraint
causes the sign change. The practical lesson is to
keep these components distinct. This is one heavily
used historical edition. Codepoints are recorded
units and the word edges and roles were supplied.
No Voynich meaning, established historical mechanism
or certified intermediate breakthrough.

## Reproduction and closure

Gunnar Johansson, Menota v0.9.9, CC BY-SA 4.0.
Freeze `4228b7c0c20b1b7d2da5d1c220caa0c67f9ccf92`. Both exact passes close. Producer
14.444 s and auditor 59.623 s, peak 376,279,040 bytes,
decoded result 2,741,591 bytes. Maximum independent
audit delta 3.9613e−13. Output verification checks
all targets, fits, original dispositions, bootstrap
and deletion readouts, output hashes and receipts.

The initial invented run's 768-step cap failure
is preserved. Per-pivot scaling repaired convergence
before registration, with identical certificate and
decision thresholds. Both full final rehearsals,
84 regressions and dispatch-only preflight passed.
The first preflight mock lacked a digest for its
invented producer output. A corrected mock supplied
that digest without reading real material. There
were no native repairs or repeats. No raw, protected,
Voynich, image or outside material entered the study.

[Protocol](../experiments/E2152_HISTORICAL_MATCHED_PAIR_DIRECTION_PROTOCOL.md) |
Closure |
[Earlier historical comparison](E2099_HISTORICAL_CONTEXT_INTERVENTION_REPORT.md)
