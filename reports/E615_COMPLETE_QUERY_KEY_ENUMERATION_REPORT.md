# E615: complete dictionary-free equation keys

## Plain-language explanation

**Question.** If we propose that six Voynich words stand for six particular
ordinary words, how many different letter rules can make those proposed
readings work? Finding the first working rule does not answer that question.

**Approach.** A new tool lists every compatible assignment to the letters in
the proposed words, within our explicitly limited one/two-symbol model. Before
using it on the manuscript, we checked it on small problems where a separate
program can try every complete key, plus larger artificial examples.

**Finding.** All 284,885 registered test identities finished. Every listed set
and completion count agreed with the independent check. Repeated identical
problems share computation: there were 5,738 distinct
execution classes, not 284,885 independent experiments.

**Limits.** This is a software qualification. It has not decoded any Voynich
word. The model assumes a fixed injective one/two-symbol assignment and literal
word equations; other writing mechanisms remain possible. Counts of ways to
fill unused letters are not probabilities or counts of readable codes.

**Next.** Register an application to the existing hypothetical word assignments,
then inspect every compatible key for ambiguity. This can separate a problem
in a proposed reading from a limitation of our finite dictionary.

## Registered question and implementation

The new `query_key_enumeration.py` traverses all literal segmentations, enforcing
repeated-unit consistency and injectivity across equations. A complete partial
key binds exactly the queried units. Its unrestricted full-key cylinder has
P(D-s,M-s) members; cylinders for different partial keys are disjoint. Dictionary
membership and additional OR observations are deliberately absent. These weaker
predicates must not be reported as fresh answers to E598's original predicates.

The scope and caps are frozen in the E615 protocol/preregistration. Empty
equations, duplicate/conflicting equations, repeated units, insufficient full
capacity, both code lengths, original 242-atom capacity, and deliberate node/key
censors are covered by fourteen fixtures. A censored enumeration never supports
an all-keys claim or an empty-family exclusion.

## Independent evidence

All 279,885 E598 question identities are retained with their own alphabets and
inventories. A separate oracle enumerates all 120/1,320 complete keys of the
two original source-free families and projects them onto the queried units.
The 5,000 deterministic scale cases use original alphabets 3/59/242 and unit
inventories 3/8/27/37, including perturbed equations and insufficient-capacity
cases. A second oracle explicitly tries all cut-length vectors for the
all-queried-unit first equation and filters the remaining equations. Generating
keys are kept in a separate AUDIT_ONLY artifact and were not producer inputs.

All binding sets and unrestricted counts agree; zero resource censors and all
five audit gates pass. Producer body 40.820836 seconds; independent audit
body 18.361812 seconds, descriptive overlapping CPU timings. Every
terminal guard is clean. No new manuscript, image or protected-partition exposure.

## Interpretation

Observation: the bounded enumerator reproduces these independent finite oracles.
Inference: it is ready for a separately registered native application within
the same scope, with independent literal/cut checks there too. No global-UD
enumeration/count, formal uniqueness, historical mechanism, language, meaning,
translation, or novelty is established. Native E611 searches remain a separate
concurrent experiment and are not used to select these qualification cases.

Sources: [protocol](../experiments/E615_QUERY_ONLY_ENUMERATION_PROTOCOL.md),
audit,
[summary](../results/E615/v1/summary.json). Original sources and prior seals
are preserved. Local research only; nothing submitted or published.
