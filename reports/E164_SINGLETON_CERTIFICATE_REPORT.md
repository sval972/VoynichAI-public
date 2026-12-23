_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E164: Exact singleton-versus-empty CTC certificate

## Question and scope

Can an exact one-character probability calculation explain false model output without relying on beam search? This adaptive diagnosis reuses all E163 frozen score matrices. There is no fitting, changed decoding threshold, new image or manuscript exposure. [Protocol](../experiments/E164_singleton_protocol_v1.md), [preregistration](../data/metadata/E164_preregistration.json) and exposure preserve the scope.

## Calculation and proof

A CTC path collapsing to exactly one nonblank label k must contain one nonempty contiguous run of k, with blank before and after. A blank inside two runs would separate them into two repeated output labels. Divide each such path probability by the all-blank path probability: factors outside the run cancel. Thus P([k])/P([]) is the sum, over every possible run interval, of the product of exp(score[k]−score[blank]) inside that interval. A stable ending-run recurrence evaluates the same finite interval sum without enumerating every path.

A strictly positive log ratio for any singleton certifies that empty is not a maximum-posterior transcript under these fixed model scores. It does not certify writing in the image, the maximum transcript's identity, or the correctness of a letter. If every singleton ratio is nonpositive, multiple-character transcripts can still beat empty; there is no full-empty optimality certificate.

When blank-minus-k has minimum gap g>=0, each interval of length l has ratio at most exp(−l*g). There are T−l+1 intervals of that length. Summing those terms yields the reported conservative upper bound, with equality for a constant gap. This mathematical bound is not a fitted image-rejection threshold.

## Complete frozen result

All 512 matrix cases and 14848 singleton ratios completed. Each model has 64 original and 64 software-repeat cases; duplicate whites and fixed-score reuse remain dependent controls.

| Model arm | Construction | Cases | Singleton beats empty | Same, every frame blank | Beam text, no singleton certificate | Beam multiple labels |
|---|---|---|---|---|---|---|
| paired_white | original_grid | 64 | 32 | 0 | 0 | 19 |
| paired_white | score_repetition | 64 | 32 | 0 | 0 | 27 |
| mispaired_white | original_grid | 64 | 32 | 0 | 0 | 31 |
| mispaired_white | score_repetition | 64 | 33 | 1 | 0 | 32 |
| paired_varied | original_grid | 64 | 3 | 1 | 0 | 0 |
| paired_varied | score_repetition | 64 | 6 | 2 | 0 | 3 |
| mispaired_varied | original_grid | 64 | 0 | 0 | 0 | 0 |
| mispaired_varied | score_repetition | 64 | 1 | 1 | 0 | 0 |

Primary mechanism prediction **PASS**: at least one paired_varied matrix has blank argmax at every position yet a positive exact singleton maximum. Secondary **PASS**: every nonempty one-label paired_varied E163beam result has a positive corresponding singleton ratio, nonvacuously (6 cases). Every multiple-label case is retained rather than reduced to a singleton comparison. Across this finite grid, every nonempty beam result also has at least one positive singleton certificate, including cases whose selected transcript has multiple labels. This observation does not establish a complete algorithm for arbitrary scores.

Paired_varied exact certificates despite blank argmax everywhere:

- original_grid, background:320:Gaussian_noise:64, repeat 1, T320: label ID 18, log ratio 0.092458519.
- score_repetition, background:40:Gaussian_noise:64, repeat 4, T160: label ID 28, log ratio 0.235766350.
- score_repetition, background:40:Gaussian_noise:64, repeat 8, T320: label ID 28, log ratio 0.928913531.


The toy panel uses four positions with blank probability 0.8 and one alternative probability 0.2 at each position. Exact transcript probabilities are empty 0.4096, one character 0.5008 and two characters 0.0896. Blank is strictly preferred at every position, but the one-character transcript has greater combined probability. The model panel shows all four preregistered repetitions of the fixed GaussianT40/A64 score block, not new physical scans or an independent noise sample.

## Verification and limits

42 fixtures pass, including exhaustive toy path products, numerical extremes and original CTC/beam controls. An independent state-graph calculation checked all 14848 ratios against the empty probability; maximum log-ratio difference4.06e-12. All15360 graph probabilities, 13859 separate interval-length bounds,512 E163 beam matches and 8 metric rows were checked. 10496 prior sealed paths pass. [Validation](../results/E164/v1/validation.json), all ratios, [metrics](../results/E164/v1/metrics.json) and [summary](../results/E164/v1/summary.json) preserve all results.

This is exact arithmetic about an imperfect known-script control model. Source labels remain editorial whole-line references with unresolved glyph/allograph/rights qualifications. Generated noise is not a representative sample of natural historical blank pages. The mathematical result is standard CTC path accounting; no novelty or decipherment claim follows. CAL/FINAL/author-test/native final sources remain closed. No GPU or Azure resource was needed.

## Next step

The [E165 proposal](../experiments/E165_design_brief.md) tests one fixed stronger empty-target coefficient with matched baseline/incorrect-label models and training budgets. Keep reading accuracy, strict generated-background refusal and reading-cost requirements separate. Preserve any failure, and require a distinct frozen source evaluation before interpreting transfer.

## Plain-language explanation

We asked whether a reader can prefer a character even though it favors silence at every individual position. We checked every possible placement of a single character, using a direct calculation that does not depend on the search decoder.

It can. In the small example above, silence is 80% likely at each of four positions. But adding up all the ways to place one character makes a one-character answer more likely than an empty answer. The same kind of effect appears in the trained reader's artificial-background scores, including cases where every position favors blank.

This explains one route to invented text. It does not prove that a guessed character exists on a page, reveal a Voynich sound, or identify a language. The calculation cannot rule out every longer answer when no single character beats silence. Next we will give empty training examples greater weight and check both whether false readings decline and whether real reading gets worse.
