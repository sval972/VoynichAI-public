_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Global consistency does not identify a reading

Internal methods addendum, v0.16 — 16 October 2026. Retrospective synthesis of
completed controls, unsubmitted and unpublished. No novelty claim or native
Voynich language, sound, meaning, key or decipherment claim.

## Abstract

We distinguish symmetry of a finite language presentation, necessary local
consistency, global key/path feasibility and intended-key recovery. A supplied
finite word-and-rule presentation has only the identity relabeling, but this
does not imply that a particular finite ciphertext identifies a key. Sound
domain filtering preserves a known answer while leaving a bounded partial-key
search censored. An independently qualified Boolean path/key encoding then
returns a full valid nonreference key for a fresh constructed passage. Separate
certificates for that key and the source key establish a lower bound of
2 (C1276) distinct keys relative to the supplied model. The result exposes
a finite identifiability failure under strong oracles, rather than a manuscript
reading or a statistical language test.

## Plain-language explanation

**What were we trying to find out?** We wanted to know whether making every part
of a candidate decoding agree with one common key would identify the intended
text, after simpler searches had run out of space.

**What did we do?** First we checked that the mathematical rules and the new
solver interface worked on small problems whose complete answers were known.
Then we hid the key of a fresh training passage. We gave the solver substantial
help: the correct alphabet, a collection of possible words and explicit rules
for how words join. We asked for a complete compatible key, without scoring
which answer sounded best.

**What happened?** The solver found a key that passed independent checks for the
whole passage. It was different from the source key, which also passed. Thus
the constraints allowed more than one reading of this constructed passage.
This shows why a plausible-looking structural fit is insufficient evidence for
a decipherment. It also confirms that our tool can now find complete compatible
keys in this kind of control, rather than only incomplete guesses.

**What are the limits?** This was a constructed known-language control with
uncertain source annotations and supplied language resources. It was not a
Voynich passage. Finding a valid key is different from recovering the source
key, and source-key recovery would still be different from demonstrating a
historically correct reading of the manuscript.

**What comes next?** Candidate readings must face an independent test that they
could fail: predicting reserved material with the same unchanged key and rules,
or agreeing with a physical or semantic anchor established independently of the
proposed reading. More candidate search alone cannot supply that missing evidence.

## Scope, sources and relation to the prior edition

The [unchanged prior addendum](earlier_addendum_v015.md) contains the supplied
annotation, fixed-sequence and unordered-vocabulary comparisons. Its claim
definitions, table prefix, figures and derived displays are preserved exactly;
the [extended claim table](claim_table.md) adds only frozen selected results.
The original [v0.15](../v0.15/manuscript.md) and all earlier versions remain intact.
No experiment, corpus statistic, solver call or protected evaluation was rerun
to create this edition.

The fixed relation has 52 (C1252) literal units, 51 (C1253) active in the
presentation, 2,257 (C1254) exposed training word types and 1,468 (C1255) joining-rule
triples with multiplicity. These are strong supplied oracles. Word types are
transductive and unordered; their availability is not an independently held-out
dictionary. Source word annotations are uncertain. The relation is a restricted
source-derived implementation, not a full grammar, morphology or semantic model
of Sanskrit and not an established Voynich mechanism.

## Presentation symmetry and finite-message identifiability

E743 exactly preserves the finite word set and ordered rule-triple multiset
under relabeling. Its full presentation group order is 1 (C1256).
That statement concerns the whole supplied presentation. It does not establish
all symmetries of the accepted language, finite-message key uniqueness or a
historical sound value. The recorded unused vocabulary-container decoding
saved minimal model input. [E743 report](../../../reports/E743_GRAMMAR_RELABELING_REPORT.md).

A finite-message alias need not extend to an automorphism of every word and
rule. Accordingly, a rigid presentation can admit several keys for a particular
ciphertext. E749 provides constructive certificates of this distinction under
the same presentation; it does not estimate an ambiguity rate for other texts.

## Necessary filters and censored searches

E744's complete local-path support and injective matching eliminate impossible
label/unit pairs soundly. Nonempty fixed-point domains are necessary, not a
complete key certificate. Its fixed artificial counterexample has no global
key despite nonempty local domains.
[Qualification](../../../reports/E744_SOUND_KEY_DOMAIN_QUALIFICATION_REPORT.md).

On E745's fresh constructed control, domain pairs changed from 988 (C1257)
to 850 (C1258) while every reference assignment and a successful path survived.
The two searches shared this case, vocabulary, rules, traversal and state limit:

| E745 arm | Full-root distinct children | Fully expanded states | Accepted-key lower bound |
|---|---:|---:|---:|
| Original | 5,052 (C1259) | 4,883 (C1260) | 0 (C1261) |
| Filtered | 4,822 (C1262) | 5,151 (C1263) | 0 (C1264) |

Both stopped with 10,000 (C1265) retained assignment states. Exact total solution
counts are NULL. An accepted-key lower bound of zero under censor is not proof
of impossibility. Filtering adds computation, so even this within-case comparison
is not an equal total-compute benchmark.
[E745 report](../../../reports/E745_FRESH_PRUNED_KEY_CONTROL_REPORT.md).

## Global Boolean existence and checked answers

E746 encodes one injective common key and an active root-to-terminal path in a
complete ranked graph. Active edges imply their literal key assignments and
continuations. Strict rank increase excludes cycles; compatible multiple paths
are allowed. The encoding is an existence relation, not a path-count encoding.
Key/path certificates extend to satisfying models, and every satisfying model
contains a path under its common map. Independent exhaustive checks covered
35 (C1266) full injective assignments and 12 (C1267) valid keys; the
independent checker examined 58 (C1268) solver answers, including the
registered intentional censors. Those proofs apply to the tiny reference solver.
[E746 report](../../../reports/E746_BOOLEAN_PATH_KEY_QUALIFICATION_REPORT.md).

The separate pinned g4 backend initially failed process shutdown with proof
logging enabled. E747's failed runtime gate is preserved despite correct saved
answers. The fixed E748 subprocess diagnostic associated failure with the proof
path; the exact low-level cause remains unknown. Only the literal no-proof
adapter qualified for independently checked positive witnesses. Backend UNSAT
status strings remain unverified without a separate proof checker; they cannot
establish impossibility or uniqueness. No engine or package-version grid was
used. [Runtime failure](../../../reports/E747_PINNED_SAT_BACKEND_REPORT.md),
[restricted qualification](../../../reports/E748_SAT_SHUTDOWN_ATTRIBUTION_REPORT.md).

## A constructive nonreference key on a fresh passage

E749 selected the first eligible passage outside both earlier cases and their
entire declared source groups. The resulting control has 41 (C1269) units
and 17 (C1270) anonymous labels. Its uniform-domain graph has 348,543 (C1271)
labelled edges; the corresponding Boolean formula has 350,708 (C1272) variables
and 2,216,011 (C1273) clauses. It used 1 (C1278) registered hidden-key solver
call and retained 1 (C1279) complete candidate. No ranking, extra model,
phase tuning or postoutcome repair was used.

| E749 certificate | Independently checked original word/rule steps |
|---|---:|
| Returned nonreference key | 23 (C1274) |
| Source key | 7 (C1275) |

The source map has 24 (C1277) labelled derivations of its literal
stream. That count is not a number of keys. Both key certificates satisfy the
original finite word/rule relation; the auditor also constructed a complete
satisfying Boolean extension of the source path. Because the returned map differs
from the source map, the visible-key set has at least 2 (C1276) elements.
Its total cardinality was not enumerated and remains NULL. These witnesses
disprove uniqueness for this finite passage and supplied relation.

The independent auditor rebuilt the complete graph and every clause, checked
the Boolean model and direct word/rule equations, and verified both paths after
output freezing. It imported no producer compiler, pruner, encoder or backend
[E749 report](../../../reports/E749_FRESH_BOOLEAN_KEY_CONTROL_REPORT.md),
[audit](../../../results/E749/v1/independent_audit.json).

## Interpretation and next research gate

E745 and E749 use different passages and methods. Their timings and successful
candidate counts do not constitute a matched performance comparison. No outcomes
are pooled into a recovery rate. E749 establishes positive feasibility and finite
nonuniqueness; intended-key recovery failed for its first candidate. The exposed
training resources and uncertainty prevent a held-out or historical accuracy claim.

This result supports requiring an independently justified predictive or physical
constraint before treating compatibility as evidence of an intended reading.
It does not validate any particular future prior, anchor or language. Such a test
must be separately registered, with unchanged key/mechanism and reserved material,
and must preserve false predictions and failed readiness gates. Closed E735,
E745 and E749 cases will not be rescued by a new score, window or vocabulary.

No native Voynich letter, sound, word or meaning has been established here.
No paper has been submitted or published. Originality relative to the full
literature, source redistribution rights, human authorship/responsibility and
external scientific review remain unresolved. This internal addendum is not a
publication-ready decipherment paper.
