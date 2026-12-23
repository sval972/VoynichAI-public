# E042 — Changing the generator's terminal rules

2026-09-22. Complete controlled implementation study. No native text was analyzed and no language was identified.

## Plain-language explanation

**Question.** The observation log showed that an explicit line-ending rule directly produces most m-ending last words. Would the program still produce its m pattern if we changed that rule?

**Approach.** We compared the unchanged program with two carefully limited edits. One turns off the entire terminal lookup. The other turns off only four changes that turn l/r endings into m endings without shortening the word. Everything else, including the starting text and the two random-seed settings, stays fixed. We repeated runs to check reproducibility.

**Finding.** With the entire lookup disabled, both resulting texts contain zero m-ending words. With only the four same-length changes disabled, m-ending word frequency falls by about82% and91%. Some m endings and a weaker preference for line ends remain in that narrower version.

**Meaning.** The strong pattern is substantially dependent on explicit ending rules in this particular program. That prevents us from treating its resemblance to Voynich as independent evidence for copying. It does not disprove copying, demonstrate Hebrew, or tell us what any manuscript word means.

**Limitations and next step.** A small rule change can alter what is copied later and which random choices the program reaches. We compare whole resulting texts; we cannot say that a particular changed word is the counterpart of a particular original word. We have tested two seed settings, not every possible run. Next we will review what evidence could distinguish manuscript writing mechanisms, and which results are suitable for a methods paper, before adding more generator variations.

## Frozen interventions and controls

[Protocol](../experiments/E042_terminal_intervention_protocol_v1.md), [registration](../data/metadata/E042_preregistration.json), run manifest, complete analysis, verification.

All versions start from the sealed E026 restricted primary build, without E041 observation instrumentation. BASE is unchanged. IDENTITY replaces just the terminal-lookup assignment in tryToTrim with the original last token. BLOCK_LR uses the original token only for ol/or/al/ar; all other terminal lookups remain active. Source diffs verify one assignment changed in each intervention; all other original file bytes, settings and downstream shortening/acceptance code remain identical.

Seeds19/55 are fixed in advance. Each variant has a separate compilation and a seed19 replay, for three compiles and nine generation processes. Both BASE seed outputs and its replay exactly match E026's raw text. Every variant's seed19 replay matches its original raw output. Both interventions change both outputs. No seed search, parameter tuning, dictionary addition or repair of the known separator-fit behavior occurred.

## Primary supply result

The denominator here is **all generated words**, after excluding the initial source line. This differs from the earlier within-r/m position statistic.

| Variant | Seed | m-ending words / all words | m-word frequency | Relative reduction from BASE |
|---|---:|---:|---:|---:|
| BASE | 19 | 709/10,823 | 6.551% | 0.00% |
| BASE | 55 | 764/10,468 | 7.298% | 0.00% |
| IDENTITY | 19 | 0/10,782 | 0.000% | 100.00% |
| IDENTITY | 55 | 0/10,858 | 0.000% | 100.00% |
| BLOCK_LR | 19 | 134/11,180 | 1.199% | 81.70% |
| BLOCK_LR | 55 | 71/10,718 | 0.662% | 90.92% |

P1 predicted at least75% reduction in both IDENTITY runs; both show100% and pass. P2 predicted a smaller m-word frequency in each BLOCK_LR run; both pass. The thresholds and direction were fixed before altered-output counts. These are descriptive decision rules for deterministic artifacts, not significance tests or population estimates.

## Positional sensitivities and zero counts

| Variant | Seed | Last-minus-nonlast m share within r/m, lines>=3 | All-lines sensitivity |
|---|---:|---:|---:|
| BASE | 19 | 60.56 percentage points | 60.45 pp |
| BASE | 55 | 61.49 pp | 61.47 pp |
| IDENTITY | 19 | 0.00 pp | 0.00 pp |
| IDENTITY | 55 | 0.00 pp | 0.00 pp |
| BLOCK_LR | 19 | 21.90 pp | 21.71 pp |
| BLOCK_LR | 55 | 12.28 pp | 12.45 pp |

Excluding one-letter words does not change the r/m-pair counts or these contrasts in any variant, but does change all-word denominators. Every one of the24 registered variant/seed/panel tables retains its full final-character inventory, exclusions, word denominators and ending fractions. Zero in IDENTITY is a valid result: r remains present, m does not. It is not evidence of equal positive rates, successful balance, or an undefined pair denominator. Where denominators are absent the analysis uses null, not zero or smoothing.

The complete line-word histograms are preserved. Generated word totals range from10,468 to11,180, illustrating downstream changes even though each output retains1,199 generated lines. Fixed seeds do not maintain corresponding random draws once control flow diverges; no paired-word inference is made.

## Interpretation boundaries

E041 attributed immediate observed edits. E042 intervenes on the implementation and measures resulting trajectories. Together they show that the strong m supply and layout pattern in these outputs depend heavily on explicit terminal rules.

The full IDENTITY intervention also removes length reductions for in/iin/iiin, so it is not a pure ending-identity manipulation. BLOCK_LR changes only four same-length mappings and preserves the remaining six, including routes that produce im. It therefore narrows that confound at the immediate edit while still changing future source material and random/control paths. We did not trace the narrower variant's surviving m ancestry, so we do not assign each residual word to a particular retained rule.

This neither proves a seed-independent invariant nor rules out all copying mechanisms. It does not establish natural-language identity, common-letter values, historical scribal practice or relative fit to the manuscript. H004 is a mechanism family; this is one restricted implementation of a Voynich-informed published generator. H009 allography and H010/H011 remain unresolved. No main holdout or new native statistic was used. Before expanding this line further, compare its evidential contribution with the remaining historical and paleographic questions.

## Verification, preserved correction and resources

Independent checks cover90 original/adapted source files, all nine raw outputs, baseline and deterministic replay controls,64,829 original word records,24 sensitivity panels and460 final-character cells. Seven scientific correctness tests pass. All920 prior unique hashes are intact.

The initial analysis omitted the protocol-required line-word histogram field. Its code, results and word ledger remain preserved. A separate v2 analyzer and result add that field; the independent verifier confirms every original metric is unchanged and both word ledgers are byte-identical. No generator rerun, threshold change or selected-result replacement followed this completion fix.

Each compile took1.21–1.25 seconds and each generation0.54–0.68 seconds, below60-second process caps. All resources were local CPU; no GPU/Azure or background process. Exact configurations, source patches and nested run payloads are hash-pinned. Next: [E043 evidence and discriminator review](../experiments/E043_design_brief.md).
