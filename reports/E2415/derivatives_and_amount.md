# E2415 | Do the headers explain the discrepancy? Can word richness encode length?

These are independent diagnostics during revision review. They use recorded metadata, authorized JPEG headers without decoding, and a mathematical example. No association score, rule changes, new source or image inspection.

## Height and compression parameters

[Header audit](../../tools/e2415_quantization.py), run after the development guard. For each of the 79 individually pinned files compare recorded height to the exact quotient 360 × requested rectangle height / requested rectangle width. Use integer division and remainder. Check the component structure, then reconstruct the quantization tables independently from DQT segments before the first scan and compare them with the library header reader.

| Files | Lower integer | Upper integer | Exact integer | Neither |
|---|---:|---:|---:|---:|
| Ledger |42|21|0|16|
| Qualified |31|14|0|11|

For the ledger, relative to the lower integer, 14 were one row below, one two rows below and one two rows above. The first script incorrectly equated falling outside the two integers with failing the original one-pixel rule. It refused on the extra case. Exactly one ledger verso outside the 56 had an integral ideal height and was one row shorter, which the old rule allowed. The corrected audit checks both predicates separately. All eleven mismatches in the qualified pairs were already flagged. Simple floor or ceiling on the exact ideal aspect does not account for every height. No inference about server internals.

The complete pair of JPEG quantization tables is identical in all 79 headers. SHA-256 of the sorted table dictionary in natural coefficient order is `2d16e89447b28b118d96eee25a52ee836aac802cee695d6f8820082ff07bcc6c`. The same tables occur on all eight flagged and eleven other qualified sheets, including all 22 faces on affected sheets and all 34 on other sheets. There is no table variation to cluster. This cannot verify a common capture session, illumination, interpolation, compression history or scene extent. [The signed face imbalance](pretarget.md) remains.

## A word law with no differences between faces

Suppose every slot is independently uniform over K spellings of identical length, first sign and last sign. For this example assume all K are represented in a fixed external fitting vocabulary. This isolates sample size without additional censoring. Each side's feature vector has entries √(Xᵢ/n) where Xᵢ counts word i among n tokens. The vector has unit norm. Let

    m(n) = sum over x=1..n of C(n,x) (K−1)^(n−x) / K^n × √(x/n).

Every coordinate has expectation m(n). Independence **between faces** gives expected inner product K m(n)m(t). Word counts inside one face need not be independent. Expected squared distance is twice one minus twice the expected inner product, i.e. 2[1−K m(n)m(t)]. For an independent pair of leaves with face counts (n,t) and (a,b), the expected inner product of their two signed difference vectors is K[m(n)−m(t)][m(a)−m(b)]. These are raw block expectations before fitting centering or scaling.

| K | Recto / verso tokens | Expected face overlap | Projection of mean difference on uniform unit vector | Expected signed inner product with independent 20/10 |
|---:|---:|---:|---:|---:|
|16|20 / 10|.559340|.149687|.022406|
|16|110 / 100|.961117|.002148|.000322|
|64|20 / 10|.195091|.134441|.018074|
|64|110 / 100|.754736|.015453|.002078|
|64|10 / 20|.195091|−.134441|−.018074|
|64|100 / 100|.741430|0|0|

Consider full uninterrupted rows of ten usable words throughout. Both 20/10 and 110/100 have the same signed differences in row count, word count, character volume, coverage, position proportions, shape and interruption count. Even with those inputs matched, differences in *total* sampling can leave different expected spelling features. Subtracting a shared training mean preserves differences between the two vectors. This provides a possible nonlinear proxy for drawing space. It does not show that native errors improve or quantify actual confounding. The real fitting vocabulary may be incomplete.

[Calculation and independent tiny enumeration](../../tools/e2415_amount.py) use no fits. Run `python -I -B -S tools/e2415_amount.py` for the expectations. Permuting word order within a face preserves every count and therefore the entire spelling vector. Such a permutation would not disrupt vocabulary identity in this comparison. No new negative control was introduced.
