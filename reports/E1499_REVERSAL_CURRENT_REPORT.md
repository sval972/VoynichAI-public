# E1499 — A word-order current beyond exact position and length marginals

5 November2026, cycle85block5. DIRECTED_CURRENT_EXCESS, AUDIT_PASS.
Native freeze e27a8c8ef6a271a76ec20055b237ceaa44039dbd.

## Plain-language explanation

**Question.** Do the two boundary flags show a preferred order that the recent
stationary, reversible word models cannot produce on average? Can frequencies
at the same line positions and word lengths account for it?

**Approach.** Count an end-y followed by a start-q positively and its reversed
counterpart negatively. Add an explicitly algebraic endpoint correction so
reversing an entire sequence reverses the result exactly. Compare the original
with 199 rearrangements that keep the paired flags' joint frequencies fixed
within each physical group, tail count, exact position and word length. Also
reverse the signs of complete physical groups to test orientation symmetry.

**Finding.** Both related transcriptions have a positive current, above every
position-and-length reference. They also pass the frozen group-orientation
criterion. The recent stationary reversible models are missing an orientation
property of these TRAIN observations, beyond the supplied positional marginals.

**Limitations.** This is adaptive TRAIN work with correlated witnesses. An
asymmetric boundary rule is only one explanation: line-specific composition,
nonstationary starts, positional interactions and shared reading errors remain.
The correction adds no physical word junction. Nothing identifies a sound,
writing direction, language, cipher or meaning. No independent novelty or
prospective discovery confirmation has been established.

**Next step.** Review cycle85, then compare an explicit directed word law with
its stationary reversible counterpart, preserving the same word marginals and
symmetrized pair law. Test unfamiliar spelling and generation, rather than
optimizing this current alone. First qualify that exact matched comparison;
old failed endpoint-chain runs stay closed.

## Frozen comparison and results

Protocol: `experiments/E1499_REVERSAL_CURRENT_PROTOCOL.md`; qualified code
`tools/E1499.py` and `tools/E1499_math.py`. Same E1165 derived TRAIN identities,
one new producer and auditor each. All original 2257 lines and 17676 tail words
retained; actual first manuscript word omitted consistently with E1498.

For q(w)=starts literal q and y(w)=ends literal y,
e(a,b)=y(a)q(b)−q(a)y(b). C is the sum on actual adjacent tail pairs plus
e(last,first), an algebraic chord. The denominator counts only actual adjacent
junctions; two-word tails have C=0. Physical groups are weighted equally.
Current units below are per1000 actual tail junctions, not bits or percentages.

| Quantity | ZL_EVA | IT_EVA |
| --- | ---: | ---: |
| Original mean C |22.704386|21.117582|
| 95% fixed-score group bootstrap |[6.426620,36.576853]|[12.014788,30.248749]|
| Slot/length reference mean |15.147737|8.308814|
| Reference minimum, maximum |[9.595352,19.774844]|[3.943193,13.081803]|
| Original minus reference mean |7.556650|12.808768|
| References at least original |0/199|0/199|
| Group-flip plus-one upper tail |.0017|.0001|
| Positive / zero / negative original groups |23/18/2|28/10/7|

Support passed before effects or draws: ZL657 tails with >=3 words in43groups,
397 statistic-mobile lines in27groups; IT1534 in45groups,1158mobile in34groups.
There are3456/6491 exact cells. A stored transposition witness establishes
variability for each certified cell; immobile lines/groups remain in all
denominators. No pooled-witness endpoint or favorable subgroup was selected.

Every reference preserves each line's full length vector/count and every
cell's paired q/y-state counts, including within-word association. It does
not preserve each line's original state bag or cross-slot coherence. Thus
exceeding it rejects this conditional slot-exchangeability version, not every
position-based model. Its nonzero mean also demonstrates why unadjusted
positive current alone would be insufficient attribution.

The 9999 common sign flips act on the sorted union of physical groups, with
the same orientation assigned to both witnesses. The plus-one fractions test
the specified joint group-reversal symmetry; the transcriptions are not
independent replications. Neither small fractions nor producer agreement
provide a universal rejection of copying, nonsemantic generation or language.

## Verification, closure and scientific status

Exhaustive finite-state checks cover reversal oddness, the endpoint correction,
two-word zeros, stationary directed/reversible expectation differences, a
positive positional alternative and stationary marginals. Tiny-cell exhaustive
permutations, separate Fisher-Yates replay, determinant/edge implementations,
exact state/denominator conservation and protected-role refusal pass.

All398 complete reference hashes/integer group summaries and9999 orientation
hashes/statistics are retained, together with2000 group resamples per view,
source identities, row digests, support witnesses and contrary groups.
Full native audit maximum difference1.4211e-14. Producer27.32s/auditor30.46s;
each uncompressed result approximately3.2MB. Journals verify exactly four
authorized frame passes, now closed. No model, teacher, raw transcription,
web source, image, VAL, FINAL or provider TEST read occurred.

This is a useful bounded mechanism constraint and a candidate pattern for
prospective testing. It does not yet meet the evaluation's certified
intermediate-breakthrough standard: adaptive reuse, prior-art assessment and
independent confirmation remain material limits. Preserve the positive result
without calling it a decipherment or a broad historical-family exclusion.
