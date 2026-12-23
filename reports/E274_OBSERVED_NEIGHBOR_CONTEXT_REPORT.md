# E274 — Integrating an uncertain neighbor is correct, but this fixed context model worsens prediction

2026-10-04. Scientific audit **PASS**; all three registered improvement predictions **FAIL**. Exact expanded-word recovery decreases492→491/500, including174→173/181changed words. Conditional surface prediction worsens for both canonical and RAW contextual sources. This closes this particular fixed context branch; it does not reject linguistic context generally or identify Voynich.

## Observed context and normalized uncertainty

Keep all500E272targets. Their predecessor must be the immediately previous word in a sealed E013source-contiguous run; no markup/exclusion/page/line barrier is crossed. Fit both members of each training word pair only when they are in the corresponding original fitting fold. The exact11,347runs contain47,811adjacent pairs; the five overlapping training fits retain191,244pair references, not that many independent observations.

At previous canonical word a, the conditional lexical distribution is [C(a,b)+G(b)]/[N(a)+1], with the existing global lexical prior G and exactly one prior pseudo-observation. Mix it9/10with1/10the existing order-two EOS source. Use the same construction on RAWwords for a matched contextual control. Concentration and mixtures are fixed; no feature search or word repair.

Infer the previous word from its **raw observation** under the existing global canonical mixture and opportunity channel. Integrate every full-text posterior alternative rather than inserting its best guess or canonical answer. This gives lexical mass T(b)+S G(b), with sum_b T(b)+S=1, then the fixed EOS mixture. Both conditional models are proper distributions of target strings and generate target length. We score conditional target prediction given observed context, **not the joint probability of a two-word passage**.

The317distinct preceding observations have316complete posteriors and one zero-support case. Across500targets,379use integrated context,120have no predecessor in the preserved run, and one falls back for zero previous support. There are no previous resource limits. Global fallbacks were declared before outcomes; no target or previous true word enters inference. Original neighbor references remain available for provenance, not as predictor features.

## All targets and declared finite comparisons

The contextual model supports499/500and preserves the original one unsupported target. Every500-case full-set canonical/RAW loss remains infinite. No failed word is omitted or given epsilon probability. The499finite comparison subset was declared from the earlier sealed support result; it does not replace the failed E272full-support gate.

Lower bits mean better conditional prediction. The left model is the first model named in each pair; the right is its reference. All123selected page-event groups and their values are retained.

| Pair | Side | Finite words | Page events | Bits/target surface | Equal-page mean |
|---|---|---:|---:|---:|---:|
| CONTEXT_CAN_vs_GLOBAL_CAN | left | 499 | 123 | 15.139875 | 15.591659 |
| CONTEXT_CAN_vs_GLOBAL_CAN | right | 499 | 123 | 14.712212 | 15.138667 |
| CONTEXT_CAN_vs_CONTEXT_RAW | left | 499 | 123 | 15.139875 | 15.591659 |
| CONTEXT_CAN_vs_CONTEXT_RAW | right | 499 | 123 | 14.520061 | 15.001527 |
| CONTEXT_RAW_vs_GLOBAL_RAW | left | 499 | 123 | 14.520061 | 15.001527 |
| CONTEXT_RAW_vs_GLOBAL_RAW | right | 499 | 123 | 14.034820 | 14.510549 |

Contextual canonical loss rises by0.427663bits per finite target compared with its global source. Contextual RAW rises by0.485241bits compared with global RAW. The contextual canonical source also loses to contextual RAW on both means. All three improvement predictions fail; no alternate smoothing, chosen context or score is used to rescue them.

Contextual modes are491/500exact overall,173/181changed and318/319unchanged; zero incorrect originals have word posterior≥99%in this sample. This remains an uncalibrated sample count. The one unsupported target and full-loss infinities stay explicit.

## Independent verification

All113fixtures pass, including20new adjacency, normalization, marginalization, backoff and EOS mass checks. Independently computed complete-word mass plus surviving EOS mass equals1in255toy cases. The independent audit reconstructs every original run boundary, adjacent/training pair reference and canonical/RAW count row. It checks6,250previous canonical candidates and17,110target conditional priors, all500evidences, modes, lengths, truths, raw/global probabilities, references, statuses, page metrics and predictions. All Fractions and references match exactly; floating NLL summaries agree within1e-10. Prior seals pass.

Primary 76.10s / audit 68.37s. No physical disk events, new source, GPU, Azure, native/protected analysis, reset, researcher contact or publication.

## Interpretation and next research

Observed raw spelling collisions still motivate context, but a correct normalized implementation does not guarantee improvement. This particular sparse bigram source, global-prior concentration1 and immediately preceding word do not outperform the existing global sources on these developmental cases. Sparse counts, dependence and source variation are possible explanations, **not tested causal diagnoses**. Worse RAW context prediction shows the failure is not limited to integrating uncertain expansions. It does not establish that uncertainty integration itself caused the regression.

Close a simple neighbor/smoothing grid. Preserve this fixed failure alongside the successful known-system492/500global result and RAW-density limitations. Synthesize a new internal paper version from sealed results, keeping old drafts unchanged and making no publication-ready novelty or translation claim. Then return to independent physical/source evidence and unknown-system discrimination. Known Old Norse actions, source identity and training annotations remain strong information unavailable for Voynich; semantic anchors and defensible writing units are still required.

## Plain-language explanation

**Question.** Does seeing the preceding written word help resolve ambiguous expansions?

**Approach.** We let the model consider every possible expansion of that neighbor, without supplying its correct answer, and compared it with the existing models and a direct written-word control.

**Findings.** This version made one more error and predicted the actual spellings worse. The direct written-word context model also got worse.

**Limitations.** The calculations are correct, but the chosen simple context model may not describe the writing well. This is a known historical system, and it does not tell us whether Voynich has linguistic meaning or what language it uses.

**Next step.** Keep the failed version, avoid a tuning loop around it, and combine the evidence in a new internal paper while pursuing independent signs and meanings.
