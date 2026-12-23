_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E177: Negative recurrent practice result with preserved numerical failure

The original E177 numerical gate remains FAIL; its original validation is absent. The separate version2 audit verifies fixed endpoint outputs and metrics, not a full original experiment PASS.

## Fixed question and corpus

Can a separately fitted literal32class reader meet practice and generated-background readiness across all four existing FIT groups? The [protocol](../experiments/E177_recurrent_FIT_protocol_v1.md), [registration](../data/metadata/E177_preregistration.json) and exposure freeze the experiment before any new updates. E176's source-free recurrent numerical qualification and the architecture/implementation dated before E174CALexposure precede fitting. No CAL result supplies an architecture, feature, label, threshold or model winner.

All 176 qualified whole lines enter, including the exact original92 and 84 additions. The literal alphabet appends apostrophe/colon to the old30class order; no old weights are reinterpreted. No mark is stripped, normalized or expanded. Original source boxes, supplied masks, gray32px views, aspect, RTL direction, two-pixel time steps and five contexts are retained. Coarse uses41inputs/24hidden per direction/4,688parameters; fine81inputs/18hidden per direction/4,748parameters. Ordinary bidirectional tanh recurrence uses zero boundary states and full line context, with no extra trainable bias beyond the existing constant feature. This is established architecture, not algorithm novelty. Both correctly paired and mispaired arms are included without choosing a winner from E169.

A wrong donor is the first subsequent cyclic row in the same source with a different literal target and a feasible target at the recipient time length. Every row has a donor; none is omitted or replaced. Fresh initialization seed177003 shared within architecture, unchanged sampler seed172003, equal-source8draws per round, fixed600rounds, fixedemptyweight4 and clipped Adam give153,600totalupdates/38,400perarm, with4,800real draws per source. No best checkpoint or background-selected threshold is chosen.

## Full practice endpoint, beam32

| Model | FIT01 CER | FIT02 CER | FIT03 CER | FIT04 CER | Equal-source CER | Exact lines |
|---|---|---|---|---|---|---|
| paired_coarse | 81.7186% | 88.4943% | 85.7639% | 78.3843% | 83.5903% | 0 |
| mispaired_coarse | 82.0556% | 81.0369% | 81.7130% | 82.0961% | 81.7254% | 0 |
| paired_fine | 77.6748% | 86.3636% | 79.1667% | 76.4192% | 79.9061% | 0 |
| mispaired_fine | 83.9090% | 82.2443% | 83.1019% | 81.4410% | 82.6741% | 0 |

CER counts edits per reference character and can exceed100%. Equal-source CER averages the four source rates. These are practice scores. Wrong-target models test correspondence under the frozen assignment, not universal chance accuracy. Distinct documentary groups do not certify independent scribes.

## Historical matched-budget reference

| Representation | E172 local equal-source CER | E177 recurrent equal-source CER |
|---|---|---|
| coarse | 46.4985% | 83.5903% |
| fine | 46.5907% | 79.9061% |

Both datasets and update counts match; initial random weights and model architecture differ. No outcome-selected winner is declared.

## Interpretation of the fixed endpoint

A larger context field does not by itself establish better reading. The recurrent paired coarse aggregate is worse than its mispaired control, and both paired recurrent aggregates are worse than the historical local readers. Every registered readiness/comparator prediction fails at this endpoint. This is a negative result for these particular architecture/initialization/optimizer/budget combinations, not evidence that recurrent context is useless or that the export is unreadable. No learning rate, checkpoint or blank threshold is selected after the result. A separately registered source-free learnability control can distinguish basic optimization readiness from physical-source uncertainty.

## Original and added practice subsets

| Model | Subset | Lines | Reference characters | Edits | Pooled CER | Exact lines |
|---|---|---|---|---|---|---|
| paired_coarse | original92 | 92 | 1816 | 1505 | 82.8744% | 0 |
| paired_coarse | added | 84 | 2101 | 1811 | 86.1970% | 0 |
| mispaired_coarse | original92 | 92 | 1816 | 1471 | 81.0022% | 0 |
| mispaired_coarse | added | 84 | 2101 | 1726 | 82.1514% | 0 |
| paired_fine | original92 | 92 | 1816 | 1420 | 78.1938% | 0 |
| paired_fine | added | 84 | 2101 | 1752 | 83.3889% | 0 |
| mispaired_fine | original92 | 92 | 1816 | 1494 | 82.2687% | 0 |
| mispaired_fine | added | 84 | 2101 | 1751 | 83.3413% | 0 |

Subset CER here pools reference characters; it differs from the equal-source primary summary. Both subsets are exposed training material, not independent evaluation. The data, label policy, sampler, donors, empty recipes and update budget match E172 exactly; recurrent architecture and initialization jointly differ. The approximately equal parameter counts do not isolate a pure context or resolution effect.

## Generated-background refusal

| Model | Decoder | Old constructions nonempty /64 | Old insertions | Reused E172 noise nonempty /16 | Reused insertions | New E177 noise nonempty /16 | New insertions |
|---|---|---|---|---|---|---|---|
| paired_coarse | greedy | 0 | 0 | 0 | 0 | 0 | 0 |
| paired_coarse | beam32 | 0 | 0 | 0 | 0 | 0 | 0 |
| mispaired_coarse | greedy | 0 | 0 | 0 | 0 | 0 | 0 |
| mispaired_coarse | beam32 | 0 | 0 | 0 | 0 | 0 | 0 |
| paired_fine | greedy | 1 | 1 | 0 | 0 | 0 | 0 |
| paired_fine | beam32 | 1 | 1 | 0 | 0 | 0 | 0 |
| mispaired_fine | greedy | 0 | 0 | 0 | 0 | 0 | 0 |
| mispaired_fine | beam32 | 0 | 0 | 0 | 0 | 0 | 0 |

All80earlierconstructions remain, plus16fixed E177Gaussian cases. Four new whites duplicate earlier rasters;12newnonwhite cases use the fixed seed177000+10000*T+A. These are synthetic writing-free controls rather than a natural-paper failure population. Empty-reference CER is undefined; false-output and insertion counts are retained.

## Registered predictions and verification

- Paired correspondence in each source, both architectures: **FAIL**.
- Every paired source beamCER<=50%, both architectures: **FAIL**.
- Both paired architectures/decoders empty on every background: **FAIL**.
- Joint engineering readiness: **FAIL**.
- Both paired recurrent equal-source beamCER below their historical E172 counterparts: **FAIL**.

The original independent audit reached194literal qualifications,352scalar source features,600sampling rounds/153,600updates and31fulloptimizer checkpoints, then failed its original1e-10scalar/matrix predicate. The complete original failed code/log remains. E183 separately reconstructed all1,088emission/hidden matrices bit-exactly, finding5gate failures in mismatched controls and no frame/greedy changes. The original gate is not changed or retroactively passed.

The version2 endpoint audit reuses E183verified matrices and checks 157fixtures, 2176fixed outputs,56primary/64subsetmetrics, 4352independent exactgraph probabilities and 34816beam lowerbounds. It does not rerun raw-source qualification or training. 13859priorsealed paths pass. [Scoped output audit](../results/E177/v2/validation.json), original failure, [precision report](E183_RECURRENT_PRECISION_REPORT.md), [summary](../results/E177/v1/summary.json), metrics, subsets and endpoint preserve the result. Beam replay uses the same previously qualified export recursion; selected/reference sequence probabilities are independently calculated. Finite-width pruning does not certify globally most likely transcripts.



## Next step

Preserve this fixed comparison without selecting a winner or tuning it on CAL. The separate source-free page-confounding benchmark tests statistical attribution, not these readers. Before additional image-model tuning, examine independent learning controls and physical label/natural-background fidelity. No practice score authorizes a Voynich translation.

## Plain-language explanation

We trained readers that can use context across a whole image line in both directions. They received exactly the same 176 practice lines and number of learning updates as the earlier local readers. We kept both image representations and deliberately wrong-answer controls.

The correctly paired coarse reader needs about 83.6 character corrections per100reference characters; the finer reader needs about 79.9, weighting manuscripts equally. All registered predictions fail at this fixed endpoint, including the comparison with the earlier readers. The practice readiness check failed, and the strict no-invented-text check failed. Every model and failed case remains in the tables.

The historical local-reader comparison changes architecture and initial random weights together, so one result cannot prove why a difference occurred. No extra practice line, new label or calibration example was added. We have separately checked fixed output records, but the original numerical gate remains failed; we have not proved that every label matches a physical glyph or that the reader works on a new manuscript. No Voynich language or translation has been established.
