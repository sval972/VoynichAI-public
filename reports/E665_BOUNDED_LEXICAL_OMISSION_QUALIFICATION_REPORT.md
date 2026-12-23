# E665: qualifying omission-tolerant constraints without false certainty

## Plain-language explanation

**Question.** Can we allow some real words to be missing from a dictionary
without either rejecting a correct map or pretending an unknown sign is known?

**Approach.** Define a model with at most Bdictionary misses across distinct
written word types. Bound the smallest number of misses that any full map must
have. Keep track of code values that have NOdictionary support as an explicit
OTHERclass rather than silently assuming they cannot be correct.

**Findings.** All132096small budget questions and1024additional length-limit
questions pass independent exhaustive key checks. No rejected model contains
a valid key, and every forced assignment agrees with every valid full key.
AtB0the new method exactly reproduces the strict method on44032cases.
This is correctness qualification only; no medical or manuscript key is recovered.

**Significance.** Dictionary omissions can now remain an explicit uncertainty.
A single dictionary-supported value does not become certain if an unsupported
value could still fit within the omission budget. That protects against a
specific source of false confidence exposed by the previous controls.

**Limitations.** We still have to supply or justify B. The true missing-word
count is unknown for Voynich, and a budget does not identify which words are
missing or prove any language. This method can stall even if a model exists
or is globally inconsistent. No accuracy or practical recovery claim follows
from small-case correctness.

**Next step.** Register known-source transfer comparing a supplied missing-type
COUNTwith a supplied lexical trust MASK. Those are oracle interventions, not
real decipherment capabilities. Preserve every original word/reference and
measure new-word readings with abstention.

## Necessary bound and conservative forcing

Fully assigned word types outside the resource contribute b0unavoidable misses.
Words containing exactly one unassigned distinct unit uform disjoint groups.
For each candidate value, count how many such word constraints fail.
All legal values outside the union of finite dictionary supports fail EVERY
word in that group; their exact remaining domain size is retained as OTHER.

The sum of each group's minimum failure count plus b0is a necessary global
lower bound. Multiunknown words and other unknown-unit ownership are relaxed,
so a low bound is not a feasibility witness. A bound above Bsupplies a checked
seed/resource/budget-relative exclusion. Candidate-specific bounds retain every
value still compatible with B. Only one surviving EXPLICITvalue with OTHER
disallowed forces a binding. An allowed OTHERclass blocks that claim even if
the finite dictionary list is a singleton. No arbitrary unused code is filled.

Duplicate written occurrences do not multiply type constraints; different
written word types remain distinct even if they decode to the same plaintext.
Source-word reuse and non-UDaliases are permitted, while unit codewords remain
injective/nonempty. All original word constraints and the global codeword domain
are retained. COMPLETE_WITNESSrequires every observed word fully expanded with
actual misses<=B; PROPAGATION_STALLEDis not a fit or a negative result.
All source-free cases finish without resource censorship; fixtures test it.

## Verification scope

14scientific fixtures cover OTHERambiguity/cardinality, alias type counting,
global capacity, missing-resource budgets, collisions, long repeated
four-character values, empty constraints and censorship without committed guesses.

Primary grid:43partial binary maps x64resources x16word-constraint subsets,
every B0..number of selected types =132096questions:
55272COMPLETE_WITNESS,55978MODEL_EXCLUDED,20846PROPAGATION_STALLED.
Additional fixed L1/L4questions:451/279/294respectively(witness/exclusion/stall).
These are a finite correctness grid, not independent manuscript observations.

Independent full-key enumeration evaluates1767424full keys, reused for
4409344budget/key membership questions. Every complete support set, frequency,
OTHERcardinality, lower bound, candidate allowance, simultaneous force and
negative proof independently replays without importing the producer.
All44032B0status/final-map comparisons match unchangedE664results. Exact
feasible full-key sets are nested with increasing B. P1–P4pass.

Code and outputs freeze before their respective evaluations/audits. Both
physical guards finish cleanly(about21s/17s). No medical/native/protected text
or image, new corpus fit, key ranking, GPU/Azure, download, publication/contact,
reset or revision of any old failed gate/source/score.

[Protocol](../experiments/E665_BOUNDED_LEXICAL_OMISSION_QUALIFICATION_PROTOCOL.md),
independent audit.
