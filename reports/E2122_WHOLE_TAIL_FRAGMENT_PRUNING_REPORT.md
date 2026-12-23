# E2122 — Minimum fragment covers preserve all recorded whole-tail partitions

## In plain language

We removed every space from the noninitial text of
each eligible line. One rule ruled out every position
where inserting a space would require more fragments
than the cheapest cover of the whole string. The other
used a first-order score for the signs at each position.
It ruled out exactly as many positions on each line as
the fragment rule. Neither predictor received the
recorded spaces, word lengths or word count.

The fragment rule ruled out about 19% of all possible
cuts in each transcription and retained every recorded
cut. Every complete recorded partition also fits a
cheapest cover. That stronger test matters because
several cuts can each fit separately while requiring
incompatible covers when used together. The first-order
score also retained every recorded cut. The two rules
tie at this pruning budget.

These are constraints on eligible transcribed lines.
They preserve many alternatives and do not locate the
spaces on their own. The fragments come from a
documented transcription convention. Next we will test
whether the same idea of a sign group changes how
similar words recur nearby.

## Frozen evidence

**STRICT_CONSTRAINT_SURVIVES_PRUNING_OPEN.** All 682 ZL
and 1,575 IT recorded partitions are compatible with
a fitting-only minimum fragment cover on their own
unspaced whole noninitial tape. Neither view contains
an individually forbidden recorded cut or a set of
individually legal cuts with a positive joint cost.
The same is true for the contiguous INTERIOR runs.

| Panel | ZL tails, cuts and pruned sites | IT tails, cuts and pruned sites |
| --- | ---: | ---: |
| ALL_TAIL | 682 tails, 4,318 recorded cuts, 4,852/25,141 sites | 1,575 tails, 11,101 recorded cuts, 11,995/62,216 sites |
| INTERIOR_RUN | 657 nonempty runs, 2,979 recorded cuts, 3,561/18,304 sites | 1,534 nonempty runs, 7,992 recorded cuts, 9,217/46,968 sites |

Pooled removal is 19.30%
and 19.28% on full tails. Physical groups weighted
equally give 21.66% [20.46%, 22.97%] and 21.95%
[20.71%, 23.30%]. The observed cut loss is exactly
zero for both rules, including fractional rank ties.
The practical retention contrast is equivalent and
the pre-registered superiority criterion does not
pass. No exact claim about the identity overlap
between the two rules' rejected positions was tested.
The whole-tail result supplies neither word count nor
placement, and recovers no reading or physical alphabet.

## Verification and closure

Both independent fits, shortest-cover recurrences,
rank arithmetic and result verification pass.
The outputs have identical bytes. Producer 4.133 s,
audit 5.106 s, 78,511 encoded bytes. Both full
invented paths and all 84 regressions pass.
The owned incompatible-cover case demonstrates
that individual compatibility can miss joint failure.
Both exact E008 phases close, with no native repair.
The transcriptions are related and the strict
training groups have a long research history.
No certified intermediate breakthrough.

[Protocol](../experiments/E2122_WHOLE_TAIL_FRAGMENT_PRUNING_PROTOCOL.md) |
Closure |
[Six-block review](RESEARCH_REVIEW_20261117_CUT_CONSTRAINT_AND_TRANSPORT_CYCLE.md)
