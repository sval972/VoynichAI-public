# E046 — Word-termination-aware competing-tail prediction

Completed 2026-09-22. Adaptive five-fold training-folio development study; no main-holdout evaluation.

## Plain-language explanation

Earlier character models were told how long each word was. That was useful for predicting letters, but could not fairly compare replacing one sign with m against replacing the longer iin ending with m. We built a model that also pays the probability cost of ending a word. Each candidate rule redistributes probability between two complete spellings without changing their total probability.

All three candidate families improve prediction when they know whether the word ends a line. Within this particular model, r/m gives the largest average improvement, l/m a smaller improvement, and iin/m a very small improvement over the basic word model. This does not identify a shared letter or sound: each rule can exploit the already known preference for m at line ends. Some pages get worse, and the longer-tail version is less consistent.

Next we will test a simpler explanation: increase the probability of m-ending words near the line end without pairing m with any particular other ending. If that explains the gains, the pair-specific interpretation would be less necessary. Even a better prediction remains far short of reading the manuscript.

## Probability space and preserved inputs

The common Q model emits25 fixed EVA codepoints and an explicit end-of-word symbol. It uses two preceding codepoints with fixed smoothing, excludes an empty word, and terminates almost surely. Observed word length is never supplied. Original spelling probabilities include the final termination event. Line/token roles and word count are still externally supplied; this is not a complete manuscript-layout generator.

Within one candidate family, nonempty-base pairs form disjoint classes. GLOBAL and LINE preserve Q(A)+Q(B), assigning its two shares by fitting-fold counts. This remains normalized for iin/m despite unequal lengths. The three families are separate alternatives; their overlapping m words are never merged or successively rewritten. First words and ineligible classes remain exactly Q. STA_BOUNDARY changes only symmetrically compatible canonical classes.

ZL contributes679 matched loci,5,647 words and29,522 characters; IT contributes679 loci,5,702 words and29,516 characters. These cover43 of the47 training physical groups. Existing five-fold assignments remain unchanged; all fitting counts exclude the evaluated folio group. The witnesses are correlated readings of the same pages. Earlier choices and repeated development use make the study adaptive.

## Primary results

Positive gain means fewer bits per original character, averaged equally over physical folios. EOS contributes to the bit cost but is not an observed character in the denominator. Old length-conditioned scores are not numerically comparable.

| Family | Witness | Gain over Q | LINE gain over GLOBAL | Positive LINE/GLOBAL folds | Negative LINE/GLOBAL folios |
|---|---|---:|---:|---:|---:|
| RM | ZL | 0.005750891 | 0.005534872 | 5/5 | 6/43 |
| RM | IT | 0.005641042 | 0.005787900 | 5/5 | 6/43 |
| LM | ZL | 0.003875748 | 0.004691898 | 5/5 | 10/43 |
| LM | IT | 0.004036724 | 0.004988458 | 5/5 | 10/43 |
| IIN_M | ZL | 0.000347041 | 0.002260253 | 4/5 | 15/43 |
| IIN_M | IT | 0.000617833 | 0.002493203 | 4/5 | 16/43 |

All three satisfy the frozen primary criterion: positive Q-to-LINE and GLOBAL-to-LINE mean gains in both sources, with at least four positive layout folds. No unique winning-family hypothesis was registered. The common mean-folio Q cost is2.393000726 bits/character for ZL and2.396931331 for IT. The r/m improvement is about0.24% of this baseline; the iin/m net improvement is about0.014%/0.026%. These percentages concern prediction cost, not percentage deciphered.

GLOBAL alone slightly improves ZL r/m but worsens the other five source/family comparisons. Adding line position overcomes those costs. In the saved models, r/m LINE has the lowest mean loss of the three, followed by l/m then iin/m in both sources and panels. This descriptive ordering could reflect how a pairwise rescaling interacts with baseline word frequencies and its pooling assumptions, not true sign identity. All three cross-family differences remain saved.

## Sensitivities, coverage and negative outcomes

| Family | Witness | Canonical Q-to-LINE gain | Canonical GLOBAL-to-LINE gain |
|---|---|---:|---:|
| RM | ZL | 0.005553484 | 0.005184575 |
| RM | IT | 0.005418375 | 0.005419260 |
| LM | ZL | 0.003875748 | 0.004691898 |
| LM | IT | 0.004036724 | 0.004988458 |
| IIN_M | ZL | 0.000355730 | 0.002194971 |
| IIN_M | IT | 0.000759788 | 0.002412596 |

Canonical filtering preserves positive means and the same five/five/four fold pattern. It does not replace primary outcomes. ALL_EVA modifications affect782/784 r/m,903/937 l/m and653/658 iin/m tokens. First words (679 each) and all other unaffected words have exactly zero gain. No observed-counterpart requirement is imposed: the density assigns probability to hypothetical spellings as well as observed ones.

Previously unseen bases account for52.47/55.97 of160.50/172.88 layout bits saved in r/m,49.72/57.38 of155.07/172.33 in l/m, and43.82/45.06 of121.44/132.38 in iin/m. Thus some gain transfers across prefixes; it is not just memorizing a small list of known paired words. These are token-weighted saved-bit decompositions, distinct from the primary equal-folio mean.

Negative folios remain in every comparison. iin/m has one negative fold per witness; its primary net advantage over Q is particularly small. The largest absolute per-folio share of GLOBAL-to-LINE bit changes is13.12%/14.15% for r/m,11.69%/13.67% for l/m and11.74%/12.78% for iin/m. Every individual folio, fold and sign is retained in the numerical results. No p-values or population confidence claims were calculated.

## Verification and operations

The independent verifier rebuilt10 baseline count files,20 choice-count files and all22,698 scores from original fitting/evaluation records, with455,269 numerical checks. It did not import the model implementation. Twenty-two scientific tests pass, including finite-mass conservation, unequal-length pairs, initial EOS exclusion, long-word stability, canonical symmetry, unseen contexts and holdout rejection. All1348 prior unique hashes remain intact.

The run took15.79 CPU-wall seconds and produced about3.15MB before its results summary. Each of ten source/fold runs was checkpointed. No fitting failure, GPU, Azure, new dependency or active process. No prior corpus or score artifact was altered.

## Scientific interpretation and next step

Observation: shallow line-conditioned probability choices help three competing complete-word densities. Inference: positional prediction is not specific evidence for r/m identity, even when word termination is scored fairly. Hypothesis: a generic m-ending preference may suffice, without any special counterpart. The relative merits of allography, contraction and lexical difference remain unresolved; no Hebrew or botanical claim follows.

E047 should freeze a partner-free binary probability rescaling of all eligible m-ending words versus other words, using the same Q snapshots and GLOBAL/LINE smoothing. Its normalization must account for the total Q probability of that infinite word class. Compute that mass through a finite absorbing Markov system and independently bound it by a forward probability calculation. Equal-capacity gains against E046 can then test whether literal pairing adds useful structure beyond a general line-end preference.

Artifacts: [protocol](../experiments/E046_word_termination_protocol_v1.md), [normalization proof](../experiments/E046_density_derivation.md), results, [validation](../results/E046/v1/validation.json), [next design](../experiments/E047_design_brief.md).
