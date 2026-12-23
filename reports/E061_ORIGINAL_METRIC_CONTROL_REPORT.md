# E061 - Original metric and word-length information on controls

## Plain-language explanation

The original published repeated-letter method performs strongly on our small known-language comparison. In the main spelling configuration it identifies29 of32 evaluation samples in the first batch and all32 in the second. This is much better than our earlier length-controlled repeated-letter test, so the distinction between the methods matters.

But word length alone identifies30 and31 of those samples. The full method and the length-only method choose the same language for31 of32 samples in each batch. That does not prove the repeated-letter information is useless; it shows that similar word lengths account for much of the agreement in these particular rankings.

There is another limit: the scores still do not give a clean cutoff between genuine known-language matches and misleading answers when the correct language is removed. Every registered acceptance gate fails. A system can rank every available choice correctly in one batch and still lack a trustworthy rule for saying that none of its choices fits.

We have not run this comparison on Voynich, and this is not a reproduction of the2016 study's missing datasets. The result supports caution about treating a closest-language result as a reading. We will document these findings in a separate internal methods note, keeping the earlier paper and all failed results unchanged.

## Frozen method and source differences

[Protocol](../experiments/E061_original_metric_controls_protocol_v1.md), results, original module output, input ledger.

The unchanged Hauer-Kondrak ProbDist.pm produces all-length word-pattern and sorted-unigram distributions and their Bhattacharyya distances. LENGTH_ONLY is our diagnostic ablation, derived from the same retained pattern population. No feature combination, fitted weight or new candidate selection is introduced. The original code remains attributed to Bradley Hauer and Grzegorz Kondrak (2016), CC BY-SA4.0; byte identity was verified in E060 and retained here.

B055 and B057 reuse the two existing, disjoint within-book query batches, not fresh confirmation. Each has16 LEV calibration and32 NUM/DEU evaluation queries per panel. Fitting remains10,000 tokens per named view. All200 serialized feature inputs match their frozen word sequences exactly, joined with single spaces and a final LF. No leading-space empty tokens or >50-character exclusions occur in these inputs. Named acquisition transformations replace the unknown original upstream preparation; the module receives removal disabled and threshold0. The four-source modern comparison is not the original380-language UDHR or35-symbol Currier Voynich dataset.

Inference uses an absolute1e-12 tie tolerance and retains raw module distances. Its anonymous score map contains no true query language. An unavailable strict calibration threshold means abstention, as before. Both batches were already exposed in development; no statistical significance or independent-language accuracy estimate is claimed.

## Complete evaluation comparisons

Every entry is a unique correct rank out of32; agreement is the number of identical unique predictions by ORIGINAL_PATTERN and LENGTH_ONLY. All evaluation queries are scorable, with no unresolved predictions in these comparisons.

| Batch | Panel | Original pattern | Original frequency | Length only | Pattern/length agreement |
|---|---|---:|---:|---:|---:|
|B055|PRIMARY|29|28|30|31|
|B055|FINAL_FOLDED|29|27|30|31|
|B055|ABJAD|30|31|30|32|
|B055|LITERAL|29|26|30|31|
|B057|PRIMARY|32|29|31|31|
|B057|FINAL_FOLDED|32|25|31|31|
|B057|ABJAD|32|29|31|31|
|B057|LITERAL|32|27|31|31|

The PRIMARY original pattern identifies6/8 Hebrew queries in B055 and8/8 in B057. That positive result remains alongside the calibration failure. Do not report only the strongest batch, or interpret31/32 rank agreement as a numerical percentage of the full metric's causal information. Pattern and length scores can differ substantially while their nearest candidates coincide.

## Calibration and absent-language limits

All24 configurations fail the registered acceptance gate. Unlike the earlier proxy, the original PRIMARY pattern correctly ranks all16 calibration queries in both batches; its failure is distance separation, not those rank errors.

| PRIMARY pattern calibration | Largest genuine nearest distance | Smallest absent-language nearest distance |
|---|---:|---:|
| B055 |0.0690192554|0.0237055608|
| B057 |0.0530039906|0.0291506859|

A threshold accepting every correct calibration match would also accept at least one of these closer absent-language matches. No threshold was substituted or deployed; every query remains unaccepted under the registered rule. This concerns one shared absolute-distance rule, not a proof that every candidate-specific or learned rejection method must fail. Testing another detector would require new justified design and appropriate independent controls; it is not undertaken here.

## Exact metric interpretation

For each of1,008 distinct query/candidate pairs, the saved ledger separates joint distance into length distance plus conditional-overlap distance:

D_joint = -log(BC_joint) = -log(BC_length) - log(BC_joint/BC_length).

The conditional term weights each length by its overlap mass; it is not E056's equal-length-weight total variation. Full decomposition retains every length contribution and zero-overlap rule. This is an arithmetic identity, not a causal explanation of language or the published Hebrew result. No native language score was calculated.

## Verification and next step

Twenty-two scientific tests pass. Independent reconstruction checks176,000 source-word entries,200 feature inputs,1,008 original-distance pairs,12,504 length terms,94,603 numerical comparisons and1,152 configuration/query decisions. Fifty-digit Decimal square roots/logarithms agree with original-module and decomposition outputs within1e-12. All1,968 prior hashes remain intact. [Validation](../results/E061/v1/validation.json). Run12.27seconds; no GPU/Azure or active job.

Close the metric/normalization variants. [E062 design](../experiments/E062_design_brief.md) prepares a separate internal methods note distinguishing exact sorting restrictions, invariant signatures, closed-set ranking and unknown-language rejection. It must preserve the positive original-metric results as well as the failures and cannot claim decipherment, replication of missing datasets or publication readiness.
