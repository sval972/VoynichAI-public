_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E312 prospective exact multi-action original-word search qualification

After independently audited E311, qualify a new complete original-word maximum
method for longer observations. Unchanged E303/E310 source validation, positive
proper EOS, full Unicode alphabet and writing channel; no corpus/native input.
Reuse all692 E295 source-free comparisons/70048 explicit original terms, plus
12 producer correctness fixtures and4 independent hand-built/tamper fixtures.
Same alpha1/10/exact weights/epsilon/bounds, no tolerance for mode or mass.

For output length m, every compatible word has length<=B*m since every action
emits at least one codepoint and consumes<=B. Compute exact proper-EOS source
continuation maximums V_t(context) up to B*m, with the already qualified exact
row-plus-second-symbol sharing. H_r(context)=max_(t0..r)V_t(context). A prefix's
probability times H_(B*m-prefixlength) is an admissible upper bound on *each*
descendant word's joint mass: its source probability is bounded, and the
normalized writing probability q(output|word)<=1. This is a deliberately loose
bound, not an assumption of practical historical performance.

Seed source-most-probable words at each length, literal query if in source
alphabet and finite supplied rule spellings; all seed scores exact, no dictionary
conditioning/truth information. Search best-first over every source-prefix
branch. Evaluate each complete original using an exact suffix DP summing all
labelled background/rule/literal writing paths; all eligible nonmatching rules
remain in each local denominator. Cut only when an exact source upper bound is
STRICTLY smaller than the incumbent jointmass. Preserve equal-mass alternatives
until lexicographic complete-word ties are settled. No Viterbi substitution for
the writing-path sum, heuristic beam or hidden sourceword-length input.

Save every scored word, expanded prefix, cut prefix and remaining frontier with
exact prefix probabilities/bounds. Independent auditor imports no producer
search/maximum/source helpers: reconstruct probabilities from word counts,
verify every bound, and check complete-tree coverage (every expanded prefix has
all alphabet children classified; every other node has an expanded parent).
Every expanded terminal is scored. Each cut/frontier on a completed certificate
has bound strictly below the winning mass. Therefore no unseen eligible word
can beat the saved word or its lexical tie. Tiny controls also exhaustively
enumerate every original and labelled writing path for exact global comparison.

Empty has unique empty original. Unsupported output is proven by segmentation
over supplied literal alphabet/emitted units (positive background ensures every
reachable output has an inverse). Resource limit is distinct: no mode, no
winningmass, support null; save incumbent/lower bound, full frontier and exact
global maximum-word jointmass upper bound. It is not zero support/probability,
posterior, evidence or calibrated confidence. Two deliberate one-expansion
limits have their complete frontier and lower/upper bounds independently checked.

Freeze16 fixtures: empty, pure literal multi-symbol, overlapping emitted units,
exact ties, word versus path distinction, incomplete frontier, source isolation,
extreme positive exact underflow, unsupported output, Unicode, nonmatching rule
denominator, invalid input/budget, valid hand-built certificate and rejection of
false bound, missing child, wrong writing mass. Four gates:all692 modes exact;
all complete/incomplete prefix certificates exact;all16 fixtures and2 deliberate
64 queries. CPU expected seconds to few minutes/under100MB results; actualPID
storage guard/all artifacts inside D. Historical feasibility remains unmeasured.

No evidence denominator, approximate winner/tie, native/protected/source change,
GPU/Azure/download/fit/language/key/semantic claim/publication/contact/reset.
After audit separately register a very small historical resource pilot for
empty, one marker and longer queries; preserve any unfinished searches.

## Plain-language explanation

**Question.** Can we select an original word for several observed symbols while
adding every possible way the word could have been abbreviated?

**Approach.** Search complete words, discard only branches proven unable to win,
save the proof, and compare with exhaustive small examples.

**Findings.** None yet; code and checks are frozen before execution.

**Limitations.** The language and writing rules are supplied. This may be slow on
large sources and does not establish a Voynich reading.

**Next step.** Qualify exact word sums, resource-limit honesty and full search
coverage, then measure a small historical pilot.
