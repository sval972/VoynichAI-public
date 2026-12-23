# E070 - Synthetic fidelity of selected external attack kernels

2026-09-24. [Frozen design](../experiments/E070_attack_kernel_protocol_v1.md); [complete results](../results/E070/v1/summary.json). No native manuscript data or external driver execution.

## Plain-language explanation

Before trusting newly available research code, we gave it tiny made-up problems where we could calculate the answers ourselves. Its probability calculations agreed with ours. Its search found the best answer in9 of12 cases, but became stuck at a worse answer in3 cases, even though those problems had only54 possible mappings.

We also found that the code removes unknown symbols before scoring. For example, removing the question mark from `a ? b c` makes `a b c` look consecutive. That behavior may matter if unknown symbols occur in real inputs. We have not measured its effect on the published findings.

These checks make the code's limits clearer. They do not translate any Voynich text. We will retain the original code and document any future adaptation separately. Next, we will test our own existing decoder on reserved known-language passages, checking whether a key learned from one passage works on another.

## Scope and provenance

Six exact AST definitions were extracted from the E069-pinned `attack_lib.py`: TrigramLM, class_arrays, attack, heldout_bits, scrambled and match_index. The module's imports, loaders, learned-unit pipeline and default entry point were never executed. Dependencies were limited to NumPy2.3.2 and Python standard-library arithmetic/random/counting. Source segments and ASTs have independent checksums in extraction records. Source code remains under its preserved MIT license.

This is function fidelity on synthetic examples, not a replication of the paper or a new implementation claim. The fixture mapping has no encryption ground truth, so optimization quality must not be described as recovery accuracy.

## Probability and boundary behavior

Across35 probability cells from three- and two-letter models, the maximum absolute discrepancy from independent scalar formulas was2.78e-17. Row normalization deviated by at most6.01e-10, consistent with the implementation's small denominator floor for unseen contexts. These are numerical checks, not language-model calibration.

Eight boundary cases confirm parity selection and no triples crossing line breaks. The interior-unknown fixture produces one triple after deletion, versus zero if the unknown position is retained as a gap. Unknown endpoints are also removed. Four empty/short/unmapped cases raise ValueError because no eligible arrays remain. The anchor scorer similarly filters symbols outside its alphabet. These behaviors were recorded without patching the source.

Three normalized-index probes matched independent score calculations. Two return an undefined index when the upper anchor is at or below the shuffled score. We preserve that undefined status as null plus an explicit NaN flag, rather than presenting it as zero evidence.

## Search quality

| Classes | Target letters | Feasible mappings | Starts reaching global optimum |
|---|---:|---:|---:|
|2|3|6|4/4|
|3|3|6|4/4|
|4|3|54|1/4|

Every search used four restarts. All12 returned mappings were local optima under the allowed reassignment/swap moves, and all12 replayed deterministically. The three suboptimal four-class outcomes were0.0570217915 bits per scored triple below the exhaustive optimum. This demonstrates a search limitation on these specific fixtures; it does not estimate its prevalence on larger data.

The evaluation independently scored264 feasible mappings across the12 cases. Larger restarts or alternate search could help, but were not tried after seeing these outcomes. No hyperparameter tuning or native data use followed the failure.

## Decisions and limitations

Keep the external kernel unchanged as a versioned reference. Before future use, explicitly define unknown-unit handling, representation-fitting scope, empty-data behavior, optimizer budget and score-based rejection. The E069 observation that unit learning precedes parity selection still limits claims of completely unseen pipeline evaluation. Neither this audit nor E066's successful controls justifies applying a language label to Voynich.

[E071 design](../experiments/E071_design_brief.md) moves our existing exact-bag decoder to separate key-estimation and evaluation passages. It uses modern known-language controls and the unchanged optimizer, so we can measure generalization without introducing the newly inspected pipeline's additional assumptions.

## Verification

11 scientific reference/extraction tests pass;35 probability cells,264 exhaustive mapping scores,12 optimized mappings,8 boundary cases and3 normalized indices independently checked. All2744 prior hashes remain intact. The synthetic run took0.30seconds; no GPU, Azure or long-running process. A pre-verification Python syntax typo was corrected before any verification result was produced. [Validation](../results/E070/v1/validation.json).
