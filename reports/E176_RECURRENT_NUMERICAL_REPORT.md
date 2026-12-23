_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E176: Source-free recurrent mathematics and CPU timing

## Question and architecture

Before training another manuscript reader, does the proposed bidirectional implementation compute the intended scores, losses, derivatives and full optimizer states? The architecture and earlier implementation were documented before E174 CAL exposure. It uses ordinary tanh recurrence in both directions, zero boundary states and the existing constant input feature as bias. Coarse41/hidden24 has4,688parameters; fine81/hidden18 has4,748. These are approximately, not exactly, the historical feedforward budgets. [Pre-CAL design](../experiments/E176_recurrent_design_brief_v2.md), [protocol](../experiments/E176_source_free_protocol_v1.md), [registration](../data/metadata/E176_preregistration.json), exposure.

Bidirectional recurrence and CTC are established methods, not a new algorithm: [Schuster and Paliwal, 1997](https://deeplearning.cs.cmu.edu/S22/document/readings/Bidirectional%20Recurrent%20Neural%20Networks.pdf), [Graves et al., 2006](https://www.cs.toronto.edu/~graves/icml_2006.pdf). Only selected methods/formalism were checked for this attribution; this is not a replication of their empirical benchmarks.

## Complete numerical grid

Seven fixed input/hidden/time combinations and three seeds yield21initializations and78objectives. Generated normal numeric arrays are the only model inputs. Empty, single, repeated and alternating targets exercise all32emission classes, including documentary punctuation. No manuscript text, pixels or feature archive is parsed; historical bytes are hashed only for integrity.

Every objective is compared against independently coded scalar recurrence, full scalar backward propagation and a complete CTC state graph. All 232500 parameter-gradient and 790056 input-gradient coordinates agree. Two seeded directional checks per objective give156checks. Exhaustive enumeration checks 18 target masses at one or three time steps. All148fixtures pass, including time reversal, repeated/empty/infeasible targets, dimension bounds, no mutation and optimizer replay.

| Quantity | Maximum independent discrepancy | Frozen tolerance |
|---|---|---|
| Forward logits | 4.44089210e-16 | 1e-10 |
| Normalized objective | 3.41060513e-13 | 1e-8 |
| Parameter gradients | 6.72457645e-11 | 1e-10 |
| Input gradients | 1.74749104e-13 | 1e-10 |
| Directional derivatives | 9.31455398e-08 | 1e-6 |

The numerical prediction is **PASS**. [Independent validation](../results/E176/v2/validation.json), case checks, generated case records.

## Source-free CPU timing and saved-state replay

Each condition uses three warmups then five timed synthetic objective-and-Adam updates. Timing is descriptive, hardware dependent and does not predict manuscript convergence.

| Inputs | Hidden per direction | Time steps | Mean update ms | Maximum update ms |
|---|---|---|---|---|
| 41 | 24 | 16 | 1.4421 | 1.5245 |
| 41 | 24 | 128 | 6.5683 | 6.9583 |
| 41 | 24 | 512 | 29.0863 | 47.0939 |
| 81 | 18 | 16 | 1.4410 | 1.5024 |
| 81 | 18 | 128 | 6.2543 | 6.9051 |
| 81 | 18 | 512 | 24.1726 | 25.6356 |

All54optimizer updates and complete weight/momentum/variance/step states at steps8/9 replay exactly. Native flushed archives retain every generated input, initialization, gradient, direction and timing checkpoint. 11991 earlier sealed paths retain their hashes. Timing records, [summary](../results/E176/v2/summary.json).

## Preserved stopped execution and limits


Qualification proves bounded numerical agreement on this grid, not universal correctness, training stability, reliable reading, source transfer or natural-paper refusal. Standard tanh recurrence can lose information across long lines; this grid does not prove that it learns useful long context. No known or Voynich manuscript model has been fitted here. No GPU, Azure, publication or contact.

## Next step

A separate [E177 FIT-only training contract](../experiments/E177_recurrent_FIT_protocol_v1.md) retains all176practice lines,600balanced rounds, every paired/mismatched arm and all previous plus new synthetic backgrounds. Record a conservative duration from these timings and actual fixed FIT lengths, then notify before launch. CAL is excluded from fitting and architecture selection; final sources remain closed.

## Plain-language explanation

The planned reader can look along an entire image line in both directions. Before giving it any manuscript training, we checked that its calculations and learning signals match separate calculations we wrote for the same generated numbers.

Those checks passed, including saving a learner and continuing it without changing the result. We also measured how long small CPU updates take. A simple file-numbering mistake stopped the first attempt safely; we kept that attempt and fixed the bookkeeping in a new version.

This is software qualification, not a new reading discovery. We have not shown that wider context helps on handwriting, that the model can avoid inventing text, or that any Voynich symbol has a known meaning. Next we can run the separately planned practice-only comparison, keeping every failed check visible.
