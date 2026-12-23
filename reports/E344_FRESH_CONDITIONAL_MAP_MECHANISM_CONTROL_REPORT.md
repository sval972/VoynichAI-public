# E344: conditional fitting improves fresh artificial edit controls

All five registered gates PASS. MIXTURE_MAP detects8/8 full-word-edit worlds, with0/8 IID and0/8 ending-only joint detections. Its full-word-edit held-out gain over HEURISTIC LOCAL is 0.413707bits/pair by mean and 0.399690 by median, exceeding both frozen0.05margins. This is a fitting-adequacy result for supplied artificial laws, not manuscript copying or decipherment. [Protocol](../experiments/E344_fresh_conditional_MAP_mechanism_controls_protocol.md); [audit](../results/E344/v1/validation.json).

## Design and arithmetic

Twenty-four fresh chains use eight fixed seeds per role. The proper generator laws match E338, while streams and fitting operators are new. Each chain supplies512 chronological fitting pairs then256 reserved pairs; an initial word is generated. All18,432 pairs and18,456 words are bound before fitting. Length and stopping are generated. Action/length caps are operational failures, not truncation or redraw; none was hit.

Every estimator uses identical fitting/reserved strings. RAW and ENDING are fitted once. HEURISTIC retains the old minimum-alignment fit. STANDALONE_MAP fits the edit law alone; MIXTURE_MAP fits the actual quarter-edit whole-word mixture against the fixed fitted ENDING background. Both start from the same heuristic parameter rows and retain exactly16 updates, no restart or best-iteration selection. HALF-action and tenth-emission pseudo-counts define a conditional MAP objective, not unregularized ML. No reserved parameters are fitted.

LOCAL uses the actual observed parent. POOL averages fitting parents of the same length/last character with original occurrence weights, including the actual parent when present. Unsupported strata give both predictors exactly ENDING; all targets remain. Each mechanism is selected once per complete word. Finite context gain could also arise from language, morphology or topic.

Before fresh draws,630 source-free projection/pool cases and eight scientific fixtures pass independently, with2,520 exact probabilities. Final binary64 MAP rows are converted to their represented rationals and normalized exactly. The receipts retain raw values, row sums and perturbation ratios within the frozen relative bound. This permits qualified exact E336/E337 word/pool evaluation, but does not make the preceding MAP training exact. Every compatible path contains at most input-plus-output-length-plus-one parameter factors; row-sum bounds preserve the scale of this numerical projection.

The independent audit replays94,792 labelled generation events, rebuilds heuristic and ENDING fits, verifies all48 MAP fits/768 updates using80-digit ordinary arithmetic, then checks all6,144 reserved pairs and67,584 exact densities through independent backwards path sums. Numerical training shares the qualified forward/backward mathematics, not the production code. All78,264 numerical comparisons pass, maximum absolute difference9.095e-13 across mixed quantities. No tolerated negative objective changes occur here. Predictions freeze before algorithmic role grading; this is not a claim that the researcher was unaware of the registered generator families.

## Complete descriptive results

Lower values in the density table are better mean complete-word losses, bits/pair. Role means weight all eight equally sized worlds. These are artificial populations; do not compare the scale directly to native or natural text.

| Density | IID | ENDING_ONLY | FULL_WORD_EDIT |
|---|---:|---:|---:|
| RAW | 7.880582 | 7.659959 | 8.096127 |
| ENDING | 7.883755 | 7.382141 | 7.992310 |
| HEURISTIC_EDIT | 9.006414 | 8.668223 | 7.757055 |
| HEURISTIC_LOCAL | 7.924802 | 7.447527 | 7.119392 |
| HEURISTIC_POOL | 7.911225 | 7.441131 | 7.712728 |
| STANDALONE_MAP_EDIT | 7.874725 | 7.618171 | 6.960943 |
| STANDALONE_MAP_LOCAL | 7.877211 | 7.406103 | 7.123398 |
| STANDALONE_MAP_POOL | 7.876695 | 7.403255 | 7.764307 |
| MIXTURE_MAP_EDIT | 7.946771 | 7.705942 | 9.453945 |
| MIXTURE_MAP_LOCAL | 7.882047 | 7.412411 | 6.705684 |
| MIXTURE_MAP_POOL | 7.879359 | 7.408363 | 7.654393 |

All worlds and three estimator arms follow. END/POOL entries are LOCAL gain over ENDING and POOL; positive is better. MAP over HEUR is MIXTURE_MAP LOCAL gain over HEURISTIC LOCAL. Only the preregistered MIXTURE_MAP joint margin is graded; standalone fitting is a fixed diagnostic.

| Role | Seed | Support/256 | HEUR END/POOL | Standalone MAP END/POOL | Mixture MAP END/POOL | MAP over HEUR | Joint detection |
|---|---:|---:|---:|---:|---:|---:|---|
| IID | 3440111 | 252 | -0.036597/-0.021819 | -0.001675/-0.003910 | +0.000680/-0.007452 | +0.037277 | False |
| IID | 3440222 | 248 | -0.056219/-0.011778 | +0.011037/-0.000798 | -0.009792/-0.002280 | +0.046426 | False |
| IID | 3440333 | 248 | -0.032886/-0.009617 | +0.006096/-0.000589 | +0.007319/-0.001008 | +0.040204 | False |
| IID | 3440444 | 254 | -0.043875/-0.023143 | +0.011928/+0.000301 | +0.002006/-0.007026 | +0.045881 | False |
| IID | 3440555 | 250 | -0.072601/-0.029864 | +0.012445/-0.000912 | +0.008223/-0.006710 | +0.080824 | False |
| IID | 3440666 | 250 | -0.033449/-0.000057 | +0.005487/+0.002425 | +0.000965/+0.003855 | +0.034414 | False |
| IID | 3440777 | 245 | -0.060225/-0.009780 | +0.001847/+0.000296 | -0.004622/+0.000527 | +0.055603 | False |
| IID | 3440888 | 251 | +0.007480/-0.002554 | +0.005192/-0.000940 | +0.008888/-0.001409 | +0.001407 | False |
| ENDING_ONLY | 3441111 | 249 | -0.064780/-0.003269 | -0.016989/-0.005262 | -0.030710/-0.005316 | +0.034071 | False |
| ENDING_ONLY | 3441222 | 248 | -0.058006/-0.020999 | -0.012349/-0.007729 | -0.025881/-0.009749 | +0.032126 | False |
| ENDING_ONLY | 3441333 | 253 | -0.054160/+0.001609 | +0.001664/+0.006404 | +0.006453/+0.007366 | +0.060613 | False |
| ENDING_ONLY | 3441444 | 251 | -0.070821/+0.002759 | -0.034784/-0.002057 | -0.051064/-0.002570 | +0.019757 | False |
| ENDING_ONLY | 3441555 | 246 | -0.087412/+0.007892 | -0.043867/-0.002433 | -0.048694/-0.000507 | +0.038718 | False |
| ENDING_ONLY | 3441666 | 250 | -0.052575/-0.014532 | -0.013326/-0.000471 | -0.015919/-0.000523 | +0.036656 | False |
| ENDING_ONLY | 3441777 | 253 | -0.048427/-0.014739 | -0.021229/-0.007953 | -0.017356/-0.013058 | +0.031071 | False |
| ENDING_ONLY | 3441888 | 252 | -0.086906/-0.009882 | -0.050815/-0.003280 | -0.058992/-0.008027 | +0.027914 | False |
| FULL_WORD_EDIT | 3442111 | 247 | +1.027762/+0.712203 | +1.035042/+0.776243 | +1.525305/+1.192306 | +0.497543 | True |
| FULL_WORD_EDIT | 3442222 | 251 | +0.900502/+0.626098 | +0.895801/+0.685046 | +1.408182/+1.084721 | +0.507680 | True |
| FULL_WORD_EDIT | 3442333 | 242 | +0.869173/+0.602537 | +0.864489/+0.624549 | +1.237146/+0.943238 | +0.367973 | True |
| FULL_WORD_EDIT | 3442444 | 253 | +0.842060/+0.585482 | +0.773541/+0.575564 | +1.221683/+0.907344 | +0.379623 | True |
| FULL_WORD_EDIT | 3442555 | 255 | +1.001136/+0.653128 | +1.018535/+0.719158 | +1.420385/+0.948339 | +0.419249 | True |
| FULL_WORD_EDIT | 3442666 | 252 | +0.802123/+0.480545 | +0.771756/+0.498950 | +1.140335/+0.724509 | +0.338212 | True |
| FULL_WORD_EDIT | 3442777 | 252 | +0.812642/+0.580990 | +0.894046/+0.697811 | +1.213018/+0.929966 | +0.400376 | True |
| FULL_WORD_EDIT | 3442888 | 248 | +0.727944/+0.505705 | +0.698086/+0.549954 | +1.126948/+0.859250 | +0.399004 | True |

Every world passes the128/256 support minimum, including novel parents and common fallbacks. Full support/role summary preserves all support counts, arms and means. Per-world archive retains original indices/seeds and near-margin status. No ambiguity abstention occurred.

Producer arithmetic 347.437s / peak 32.60MiB; independent numerical work 616.630s / total 661.745s including 37,568 prior bindings. All four guards closed without physical storage faults. No native/natural corpus, protected text, GPU, Azure, publication, contact or reset.

## Inference and next phase

All-path fitting materially improves prediction when a full-word-edit mechanism is supplied. That supports testing this operator further; it does not retrospectively rescue E340 or establish its mechanism in the manuscript. Eight positives and sixteen negatives do not establish population sensitivity or specificity. Ordinary-language dependence is a separate confound, so a source-faithful natural contrast is required before a new native question. Keep the fixed weights, iteration budget, fallback and every diagnostic arm; no postoutcome tuning or language/key selection follows.

## Plain-language explanation

**Question.** Does learning from all possible edit histories predict new examples better than learning from just one guessed history?

**Approach.** Generate new examples from known editing and non-editing processes. Give both fitters the same training strings and test their predictions on reserved strings.

**Findings.** The new mixture-trained fitter improves prediction on the editing controls and detects all eight. Neither type of non-editing control passes the joint detection rule.

**Limitations.** These are invented two-character worlds with known rules. Better prediction is not a translation, and ordinary language can also depend on neighboring words.

**Next step.** Check the same method on source-faithful ordinary-language pairs before considering a separately registered manuscript trial.
