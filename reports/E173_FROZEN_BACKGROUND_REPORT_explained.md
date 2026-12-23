_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E173: What causes the frozen finer reader to answer on synthetic empty images?

This explanatory edition preserves the [original report](E173_FROZEN_BACKGROUND_REPORT.md) and adds an explicit interpretation of the verified local preferences. No numerical result changes.

## Question and fixed experiment

E169 improved exposed practice reading while failing strict refusal on three synthetic constructions. This registered diagnosis retains every80construction, allfour frozen30classarms and bothdecoders. It changes no weights, labels, objective or cutoff. E172's distinct literal32classreader is excluded. [Protocol](../experiments/E173_frozen_background_protocol_v1.md), [registration](../data/metadata/E173_preregistration.json) and exposure precede reconstructed matrices and diagnostics.

The64oldrasters and16E169Gaussian constructions retain their exact recipes, including fourwhite duplicates and12newnonwhite rasters. Correct/wrongtarget arms remain. All320finiteemission matrices are retained in matrix ledger with raster/feature/matrix hashes; all640recreated outputs match frozen evaluation. No manuscript text or pixels are parsed.

## Full construction ledger summaries

| Arm | Cases | All-frame blank | Greedy nonempty | Beam nonempty | Positive singleton | Positive singleton with all-frame blank | Beam exact mass > empty |
|---|---|---|---|---|---|---|---|
| paired_coarse | 80 | 80 | 0 | 0 | 0 | 0 | 0 |
| mispaired_coarse | 80 | 80 | 0 | 0 | 0 | 0 | 0 |
| paired_fine | 80 | 77 | 3 | 3 | 3 | 0 | 3 |
| mispaired_fine | 80 | 80 | 0 | 0 | 0 | 0 | 0 |

Counts are descriptive construction counts; shared recipes, duplicate whites and reused controls do not form an independent failure-rate population. A positive singleton means that one complete one-label transcript has greater CTC probability than empty. It is a mathematical model preference, not evidence of ink or glyph truth. A nonpositive maximum singleton does not rule out longer competing transcripts. Beam32 prunes paths and does not guarantee globally exact MAP decoding.


The plot retains all construction points; identical rasters can overlap. Its zero lines mark model preferences, not a chosen rejection threshold.

## Paired fine nonempty cases, within the full80case ledger

| Fine paired construction | Nonblank frames | Greedy length | Minimum blank margin | Maximum singleton log ratio | Beam minus empty log mass | Beam codepoints |
|---|---|---|---|---|---|---|
| prospective_Gaussian:80:64 | 1 | 1 | -0.8350709317913854 | 0.8350728222003952 | 0.835072822200396 | U+05D2 |
| prospective_Gaussian:160:64 | 1 | 1 | -1.944958812254784 | 1.9449591067327088 | 1.9449591067327088 | U+05D4 |
| prospective_Gaussian:320:64 | 1 | 1 | -0.751578005534828 | 0.7527937251194005 | 0.7527937251194006 | U+05DE |

Nonblank argmax frames expose a local preference in the learned scores. Multiple adjacent same-label frames collapse to one symbol, so decoded length need not equal that frame count. A positive summed singleton ratio can also occur with every frame favoring blank; the full table records whether that separate mechanism occurs here. These diagnoses describe the frozen model's arithmetic and do not causally attribute a failure to a particular source stroke or feature. No background-selected refusal threshold or new loss is proposed as a validated remedy.

All three paired-fine failures contain exactly one nonblank argmax frame. No positive singleton certificate with every frame favoring blank occurs in any arm at this frozen endpoint. Thus local nonblank preference is observed in these failures; the separate all-frame-blank path-accumulation failure demonstrated in E163 is not observed here. This does not exclude a higher-probability longer transcript in an apparently empty case or establish a general refusal guarantee.

## Correctness prediction and limits

The registered audit prediction **PASS**. This is a correctness audit, not improved reading. 22fixtures pass. Independent scalar features and saved weights reconstruct320matrices; all640outputs/selected probabilities agree, all9280singleton values agree with separate sequence graphs and9280direct interval sums. Maximum scalar emission difference2.84e-14, interval difference1.75e-12 and graph difference9.17e-13 remain within preregistered tolerances. Every greedy collapse identity and10240pruned posterior bounds pass. 11363priorsealedpath hashes and33LR002source/review paths pass. [Validation](../results/E173/v1/validation.json), [summary](../results/E173/v1/summary.json), [metrics](../results/E173/v1/metrics.json).

The singleton path topology is established prior art, including Zeyer et al.2021Lemma3.11, reviewed in [LR002](LR002_CTC_RELIABILITY_REVIEW.md) and [primary paper](https://arxiv.org/pdf/2105.14849v2). Neither that theory nor these synthetic scores identifies a Voynich sound, language or word. Natural-paper refusal, physical contour ownership, target fidelity, unseen-source accuracy and rights remain open. No CAL/FINAL/unselected/author-test/native content, fitting, GPU, Azure, publication or contact is used.

## Next step

[Separate frozen CAL qualification/transport proposal](../experiments/E174_design_brief.md) applies E172's unchanged FIT-defined documentary policy to the previously qualified CAL sources. Its original failure and exposure remain, and insufficient rows must again prevent inference. A later registered natural-paper control can test whether synthetic refusal says anything about actual empty page regions without claiming population calibration.

## Plain-language explanation

We asked why an earlier reader sometimes produced a mark on images constructed to contain no writing. We kept that reader's answers fixed and examined all its empty-picture cases, including the successful ones.

There are two different things to check. The reader can locally prefer a character in part of a picture. Also, the decoding process can add many possible routes to a character and make its total score larger than the score for an empty answer. We counted both, instead of treating a strong-looking blank score as a guarantee.

The paired fine reader produced a nonempty answer on 3of80constructions. The tables show the frame preferences and total scores behind each failure. These are reused synthetic pictures, so the counts are not an estimate of how often it will fail on real manuscript pages. Checking the calculations does not turn a false answer into a correct reading.

In each of these three failures, exactly one small image position made the reader prefer a character over blank. Both decoding methods kept that mistaken answer. So these particular failures are not explained by adding up weak character routes while every position prefers blank; that other mechanism remains a separate known risk.

Next we will evaluate fixed readers under a separate source contract and investigate real empty-paper controls. No Voynich translation has been produced.
