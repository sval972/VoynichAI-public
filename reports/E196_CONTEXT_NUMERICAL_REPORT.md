_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E196 — Same-parameter horizontal context passes bounded numerical qualification

2026-10-04. Generated numerical arrays only; no historical or manuscript reading.

## Question and frozen comparison

Can a pixel reader use the wider dilation configuration without breaking its forward calculation, derivatives, CTC objective or optimizer replay? Both configurations retain the same 7,696 parameters and exactly matched initialization. The near path uses horizontal dilations (1,1,1), the wide path (1,2,4). Their receptive spans are seven and fifteen input columns. Sparse support and edge padding also change; this is a test of the named configurations, not an isolated causal intervention on abstract context width. Even-width, 32-high canonical contiguous inputs retain one output frame per two input columns. Old readers and checkpoints remain unchanged.

## Fixed qualification results

| Quantity | Observed | Registered requirement |
|---|---:|---:|
| CPU double points | 12 | 12 |
| GPU float32 points | 12 | 12 |
| Maximum double discrepancy | 2.207123372954811e-13 | <= 1e-10 |
| Maximum GPU float32 discrepancy | 1.508429424479374e-06 | <= 1e-5 |
| Finite directional checks | 48 | 48 |
| Maximum scaled directional error | 5.147325553003409e-09 | <= 1e-6 |
| Qualification optimizer updates | 18 | 18 |
| Bit-exact full global states | 4 | 4 |

All gates pass. Twelve points cover both contexts, widths 8/34/338 and positive/empty targets. The direct NumPy spatial forward/backward implementation and explicit CTC gradient agree with separate Torch calculations. Four fixed directions per point check parameter and input derivatives. GPU float32 comparisons include rounded inputs/parameters and CPU double CTC. Explicit feasibility remains mandatory; zero-infinity loss erasure is disabled.


## What this establishes and what it leaves open

These finite cases qualify arithmetic and reconstruction for the planned configurations. They do not show convergence, correct physical glyph units, improved reading, robustness to unknown hands, a language or a translation. The eighteen random-input optimizer steps are plumbing checks, not training evidence. E191 fit/refusal failures and E174 heldout transport failures remain. A separately registered generated-shape learning comparison must precede another historical FIT run; neither qualification nor a FIT winner authorizes selection on exposed CAL.

## Plain-language explanation

**Question.** Can we safely test a reader that looks farther to the left and right while keeping its size the same?

**Approach.** We checked both versions on invented numerical inputs. We calculated the answers through two different mathematical routes, checked how tiny changes should affect them, and replayed every short update.

**Findings.** Both versions pass these checks. The wider version sees fifteen columns rather than seven and has exactly the same number of learned parameters.

**Limits.** Correct calculations do not guarantee useful learning or decipherment. These were generated arrays, not manuscript letters. More context remains one possible explanation for omissions, not an established cause.

**Next step.** Test learning on simple invented shapes and width variations, then compare the two settings on the same known-script practice images at a frozen budget if the engineering gate passes. Continue independent language/mechanism and manuscript-structure work.

[Protocol](../experiments/E196_context_numerical_protocol_v1.md), [summary](../results/E196/v1/summary.json), [validation](../results/E196/v1/validation.json), [previous error diagnosis](E195_READER_ERROR_ATTRIBUTION_REPORT.md).
