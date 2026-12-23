_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E118: Fixed Arabic learning curve

Registered/completed2026-10-01. [Protocol](../experiments/E118_arabic_curve_protocol_v1.md), [registration](../data/metadata/E118_preregistration.json), [results](../results/E118/v1/summary.json). No new source text, book or native exposure.

## Question and method

After E116's failed small-budget gain prediction, can additional fitting data improve the unchanged predictors? The four registered inequalities require CTX and EDGE absolute mean loss8192 below512 in each view. All four pass. Gain recovery was an observation, not a registered sign or monotonicity prediction.

Retain all16 E11664-window evaluation draws per view. Reconstruct original512 fitting draws, continue the same RNG over remaining pool indices, and fit sorted prefixes of32/128/512/2048/8192 windows. Keep alpha0.5, strength20, lengths/position, codepoints and the trained-vocabulary UNK policy unchanged. Each window contributes three boundaries. All64 original128/512 model, prediction and score rows match E116 exactly.

## Observations

Means in bits/target;3072 evaluation occurrences per view/budget. Overlapping draws are not independent replicates. Positive draws count EDGE beating CTX on actual targets.

| View | Fit windows | U loss | CTX loss | EDGE loss | CTX minus EDGE | Positive draws | Unknown occurrences |
|---|---:|---:|---:|---:|---:|---:|---:|
| INCLUSIVE | 32 | 4.118917 | 4.264111 | 4.288816 | -0.024705 | 1/16 | 337/3072 |
| INCLUSIVE | 128 | 4.056849 | 4.142408 | 4.214208 | -0.071800 | 1/16 | 22/3072 |
| INCLUSIVE | 512 | 4.050633 | 3.999326 | 4.123410 | -0.124085 | 0/16 | 1/3072 |
| INCLUSIVE | 2048 | 4.040710 | 3.915355 | 4.005708 | -0.090353 | 2/16 | 0/3072 |
| INCLUSIVE | 8192 | 4.038240 | 3.871503 | 3.834223 | 0.037280 | 9/16 | 0/3072 |
| UNMARKED_PARAGRAPHS | 32 | 4.053202 | 4.151293 | 4.178817 | -0.027524 | 0/16 | 277/3072 |
| UNMARKED_PARAGRAPHS | 128 | 4.019147 | 4.119322 | 4.199020 | -0.079698 | 0/16 | 12/3072 |
| UNMARKED_PARAGRAPHS | 512 | 3.994035 | 3.955089 | 4.094805 | -0.139715 | 0/16 | 1/3072 |
| UNMARKED_PARAGRAPHS | 2048 | 3.985097 | 3.848623 | 3.980472 | -0.131848 | 0/16 | 0/3072 |
| UNMARKED_PARAGRAPHS | 8192 | 3.976420 | 3.796281 | 3.802160 | -0.005879 | 8/16 | 0/3072 |


Panels show descriptive means, use their own axis scales and contain no confidence bands. Figure values are independently checked against all40 plotted cells; all panels visually inspected.

At8192, inclusive mean gain is0.037280, with9/16 draws positive and a draw range[-0.066406,0.146850]. Unmarked mean gain is-0.005879, with8/16 draws positive and range[-0.160856,0.116819]. These ranges describe the fixed developmental draws; they are not confidence intervals. No statement of reliable positive source-population gain follows.

Both gains first become more negative through512 and then recover at larger budgets. This nonmonotonic relative behavior coexists with improving absolute losses at the large-budget endpoint. It prevents interpreting the earlier512 negative means as a stable absence of association. It does not prove sparsity is the sole cause.

## Coverage and limits

At32, approximately11.0%/9.0% of inclusive/unmarked targets fall into UNK; at128 this is0.716%/0.391%, at512 one occurrence per view, and at2048/8192 none. Because the fitted vocabularies change, especially at32, this is not a clean fixed-alphabet learning curve: UNK coarsens different targets at different budgets. The unchanged model policy is documented rather than retrospectively replacing it. At512 the known-only gains are-0.123904/-0.139303; at8192 known-only and overall gains coincide.

Unseen edge-context occurrences fall from82/106 at512 to3/10 at8192. Mean nominal EDGE-extra parameter counts rise from5891/5825 to10391/9937. These are descriptive coverage figures, not measured effective degrees of freedom or a causal explanation. The full machine-readable table records vocabulary ranges and all unseen-context totals.

This is one edited work, three pooled fitting books and one calibration book. Book role/topic shift remains. Inclusive and unmarked views contain different text; differences cannot isolate editorial marks. Unresolved primary notation conventions remain. Larger Arabic-budget results must not be compared with smaller native-budget results as matched language contrasts. This cannot identify a Voynich language or a glyph's sound value.

## Verification and retained failures

Independent replay checks every nested draw, snapshot, count table, probability/loss and aggregate, plus the exact E116 rows. 160 fits, 30,720 predictions, 92,160 probabilities, 17 scientific tests and 7,204 prior artifact hashes pass. An initial implementation equality assertion compared JSON lists with equivalent runtime tuples; it stopped before saved models/scores. Its started record, tests, runner and explicit failure note are preserved in results/E118/implementation_attempt_001. Only the equality check was canonicalized; scientific rules stayed fixed.

The Arabic curve/reference/model tuning branch is now closed. E116's failed prediction and E117's unmarked failure remain unchanged. [Next design](../experiments/E119_design_brief.md) synthesizes these limits into an additive paper companion and updates the research roadmap before choosing independent historical/semantic evidence.

## Plain-language explanation

We gave the same predictors increasingly large samples of Arabic text and asked them the same questions each time. The simpler predictor knows word lengths and where the word sits in our small window. The other also knows the previous word's last letter.

Both got better with much more fitting text. At the largest sample, the extra ending information helped a little in the inclusive view and was about tied in the unmarked view. At intermediate sample sizes it had hurt. This is a useful warning: a predictor's failure at one sample size does not establish that the relationship is absent.

These are repeated samples from a single edited book collection. The smallest samples also lump many unseen letters into one bucket, so their scores require particular caution. This work improves our method for judging evidence; it is not a translation breakthrough. Next we will record what the whole Arabic study changes, then move toward independent historical or semantic clues rather than continuing to tweak this predictor.
