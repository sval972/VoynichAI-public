# E1820 — Can a correlated four-spelling chain reproduce the three rates?

## Choice and exact sources

Use the [six-block decision](../reports/RESEARCH_REVIEW_20261108_PRODUCT_SUPPORT_AND_HISTORICAL_CONTROL.md).
Independent-position states miss some strict native
comparisons, and a known historical edition can have
the same limitation. Select a different shared state.
Its four known spellings have exactly three one-edit
edges forming one chain. The alternative complete
two-site state has four edges and a different balance
of pair and triple relationships. The disjoint-link
mechanism supplies an existing third comparison.
E1789 tests placement of observed three-word paths.
It does not assess this four-word production model.

Use one exact E008 derived TRAIN pass and one exact
authored E1815 observation and fit archive pass per
phase. The history queries return UNKNOWN within
coverage and are manually reconciled with E008,
E1588, E1784, E1798–1801, E1815 and E1819. Keep the
E1815 cohort, rates and two word laws in both unit
definitions. Verify the fitted word-weight digests.
No raw, images, protected, external source, earlier
result payload, nested verifier or native retry.

## Chain state and matched targets

Each state uses four distinct words. Each consecutive
pair in a path differs by one edit, and every other
pair differs by more than one edit. Draw words
independently and uniformly from that state's four
forms. The exact, one-edit and double-edit rates
are .25, .375 and .15625. The last rate is the
average of the squared degrees divided by sixteen.
Singleton states retain leftover word mass. Mix
IID, singletons and the chain family freely at each
fixed word marginal, as in the two-site packing test.

Compute the maximum possible chain-state mass by
packing the known paths under the word marginal
capacities. With at most 6,000 paths in a cell use
the exact E1815 replay of a solver proposal and
price bound. With more use a fixed lexical greedy
packing and the mass of all participating words
as an upper bound. If full-stock enumeration exceeds
100,000 distinct paths, use zero lower mass and one
upper mass for that representation and fold.
These are conservative resource fallbacks and leave
the model definition unchanged.

Use the E1815 three-rate targets, equal-group weights,
exact guards, .005 pair margins, .001 double margin
and all deletions. Classify exact construction,
pair or joint obstruction, and unresolved separately.
Require all panels for a common result. A chain
construction establishes rate capacity, with historical
word creation or actual copying order still unresolved.

Qualify independent central-link and endpoint enumerators,
a four-form state, a cycle rejection, exact packing
and fallback bounds, and a large invented graph.
Run both full invented phases and verify time and memory.
Local CPU, hard 180 seconds and 512 MiB per phase,
fold checkpoints and under 16 MiB output.
