# E1503 — Interior sharing does not meet the joint witness criterion

5 November2026, cycle87blocks3–4. UNRESOLVED, AUDIT_PASS.
Freeze dbd66b88e83d602b29d27e0feb79d18ca08df060 before all input reads.

## Plain-language explanation

**Question.** Do different words on a line share a specific grammar-defined
middle section more often than their word frequencies, positions and lengths
predict, beyond exact repeats and one-edit pairs?

**Approach.** Parse the fixed NormalWord structure. Keep words with exactly one
MantleCore span of at least two literal characters. Count unordered pairs with
equal interior strings and at least two insertion/deletion/substitution edits
between whole words. Compare with exact expected counts and199 complete word
rearrangements between matching group/count/position/length slots.

**Finding.** IT shows a modest excess. ZL does not: its equal-group original
rate is slightly below the exact expected rate, with an interval crossing0.
The frozen joint criterion is unmet. This does not establish a robust interior-
reuse pattern across the two witnesses or favor a root-copy mechanism.

**Limitations.** MantleCore is a source model label, not a historical morpheme.
Literal EVA units, source-defined word structure, different witness coverage
and adaptive TRAIN reuse remain. Both pooled deltas are positive, but pooled
weighting cannot replace the registered equal-group endpoint. No language,
meaning or general quasi-repetition novelty is established.

**Next step.** Park this interior/cutoff/reference branch. Return to E1499's
robust orientation constraint: test body order while supplying each line's
entire word inventory, endpoint words and full length vector. This can separate
that boundary/composition reference from residual ordering, without changing
the interior study or reopening E713's original grid.

## Fixed endpoint and results

Protocol `experiments/E1503_INTERIOR_COHERENCE_PROTOCOL.md`, code
`tools/E1503.py`/`tools/E1503_math.py`. All2257lines/17676tailwords retained,
actual first MS word omitted as before. Exactly one source unit, span minimum2
and edit cutoff2 were selected before native data. All original unordered tail
pairs remain the denominator, including ineligible zeros. No copied-word or
one-edit event enters the count. Within-line word reordering leaves the
statistic invariant, unlike E713's boundary-order statistic.

Rates/deltas per1000original unordered tail pairs, equal physical groups.
Intervals are2000fixed-score group resamples of observed-minus-exact-expected.

| Quantity | ZL_EVA | IT_EVA |
| --- | ---: | ---: |
| Original rate |24.810967|21.680648|
| Exact conditional expected rate |25.251892|20.057439|
| Delta |−.440925|1.623209|
| 95% delta range |[−4.117450,2.259605]|[.332094,2.954059]|
| Pooled delta |2.249655|2.980619|
| Negative-delta groups |11/43|12/45|
|199reference min/max|[22.331788,28.507289]|[18.234705,21.545310]|
| References at least original |105/199|0/199|

IT meets the unilateral excess conditions, but ZL fails all corresponding
positive conditions. Neither view supplies the joint avoidance result.
Reference means25.147490/19.951240 fluctuate around the exact expected rates;
the exact fractions, not MonteCarlo averages, define the primary deltas.

The slot reference preserves the complete word multiset in every cell,
including spelling, grammar membership, interior identity and within-word
association. It also preserves every line's full length/count vector. It
does not preserve each original line's word bag or latent style/topic.
An excess could reflect those effects rather than causal material copying.

## Support and retained uncertainty

Support was evaluated before effects, expectations or draws. ZL has9849eligible
pair opportunities across43groups,395mobile lines/27groups; IT24283across45,
1168mobile/37. All gates pass. Actual pair-event counts469/1146 use18267/50679
original pair opportunities. No sparsity rescue or alternate denominator.

| Word-level reason | ZL tokens | IT tokens |
| --- | ---: | ---: |
| Eligible |3661|8770|
| Outside NormalWord |199|576|
| No MantleCore |979|2817|
| Short MantleCore |161|513|

All cases, digests, spans, group/fold/source pointers and immobile zeros remain.
The grammar comes from manuscript-informed external structure; its name and
parse do not establish physical segmentation or a linguistic stem. Related
transcriptions are robustness views, not independent manuscripts.

## Verification, pre-native guards and closure

Recursive/bottom-up span parsers recover the old exact production counts on
every source word. Owned cases verify epsilon, multiple/short/outside spans,
ambiguity refusal, edit0/1/2, symmetric/order-invariant pair counts and original
denominators. Tiny-cell enumeration agrees with exact conditional expectation;
weighted type counts versus labelled occurrences agree as reduced fractions.
Independent Fisher-Yates, duplicate lifts and mobile witnesses pass.

All398reference hashes/integer summaries, exact per-line/group expected
fractions,2000resamples/view and source identities agree. Native maximum
audit difference1.777e-15. Rates and fraction sums independently rechecked.
Producer71.91s/auditor51.29s, approximately2.61MB uncompressed each.
Exactly four new TRAIN-frame and two owned-structure passes consumed/closed.
No raw/source page/cache/image/VAL/FINAL/providerTEST/teacher/model phase.

An initial source-free missing-helper alias failure/code is retained. The
pre-native commit check later rejected trailing blank lines and correctly
prevented any input access. Original failed code is archived byte-for-byte
with raw/archive checksums; only current-code whitespace and pending bindings
changed before the successful freeze. This was not a late-commit native run.
All old source/compiler/native scopes and prior failures remain unchanged.

No certified intermediate breakthrough. Preserve the asymmetric witness
result, without selecting a new unit, cutoff, subgroup or stronger claim.
