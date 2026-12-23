# E744 — Sound pruning qualified; nonempty domains still do not establish a key

16 October2026. Source-free method qualification complete. No natural or native
cipher, language preference, new decoding benchmark or manuscript reading tested.

## Plain-language explanation

**Question.** Can we discard impossible letter choices before an expensive key
search, without accidentally discarding a correct reading?

**Approach.** First keep locally possible word paths. For every occurrence of an
anonymous symbol, collect the known units that could appear there on a complete
path. Intersect those possibilities across its occurrences. Then remove choices
that cannot coexist in a one-to-one letter assignment. Repeat until stable or
until a fixed resource limit is reached.

**Finding.** The fixed small cases pass exhaustive checks: all valid keys survive,
some impossible choices disappear, and the filtered and original solvers return
exactly the independently enumerated key sets. Importantly, one case still has
nonempty stable domains even though no complete key exists. The method correctly
treats that as unfinished reasoning rather than a solution.

**Significance and limits.** This adds a logically justified pruning step. It is
not evidence of Voynich's language or a successful real-cipher recovery. Passing
local checks cannot substitute for finding and verifying a consistent full key.

**Next step.** Register one fresh constructed known-language control, excluding
the old E735 source case and physical source group. Compare the unchanged bounded
solver with and without this filter; retain ambiguity and censors, with no cap,
case or prior rescue after the outcome.

## Method and soundness

The relaxed DAG uses stream position and pending lexical prefix. Complete local
paths preserve within-emission equality patterns and current domains, but do not
yet require one global value for a repeated label across different words. A
complete backward pass removes dead continuations before root-reachable edges
are retained. Zero-emission transitions preserve the qualified rank rule.

For each observed position, support is the union of unit values on every viable
edge covering it. Any genuine key/path must use one of those values there.
Intersecting support across a label's occurrences therefore cannot remove a true
assignment. Every globally injective key also induces a full bipartite matching
of its remaining domains. Removing pairs unsupported by any such matching is
likewise necessary, without proving that the matching belongs to one word path.

The source-free directed-cycle word example demonstrates the gap: local paths
and injective domains remain mutually possible in aggregate, while every complete
key violates a cross-word relation. The global key solver still returns no key.
This negative example is an implementation limit check, not a newly proposed
text generator or a semantic inference.

Only complete relaxed graphs may filter keys. A capped graph returns the last
fully certified stage domains; its incomplete edges cannot become exclusions.
The original assignment solver is preserved. A separately named exact copy adds
only optional domain and complete-edge filters; its batch traversal and original
state/edge accounting are unchanged. The copy receipt specifies every replacement.

## Qualification and verification

All14 fixtures pass. The9 registered cases cover35 full injective assignments,
of which12 are valid reference maps. Independent literal word/rule path products
reproduce every map and labelled count. Both unfiltered and filtered solvers match
those full references, including all word/rule witness emissions and spans.
The checker rebuilds every completed relaxed graph, positional support,
domain intersection and matching-support decision without producer helpers.
All4 intentional cell/edge/pass/time censors preserve the initial domains and
provide no unsafe edge filter. P0/P1/P2 pass.

No optimization prior, natural corpus, cipher/reference file, new native unit,
protected text or image was used. Input dictionaries remain untouched. Both
storage guards finish cleanly; CPU seconds only, no network/GPU/Azure/reset.
The fixed qualification matrix is closed without expansion or replacement.

[Protocol](../experiments/E744_SOUND_KEY_DOMAIN_QUALIFICATION_PROTOCOL.md) ·
[Independent audit](../results/E744/v1/independent_audit.json) ·
Exact solver-copy receipt.
