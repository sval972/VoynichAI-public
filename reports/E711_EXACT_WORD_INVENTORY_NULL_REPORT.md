_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E711 — Exact expectations when complete words are rearranged

Completed 16 October 2026 UTC. Artificial controls only; no new manuscript
analysis, language identification, or decipherment.

## Plain-language explanation

**Question.** Some symbols tend to begin words and others tend to end them.
If these symbols often meet between words, is that evidence of an ordering
rule, or could the same words produce that pattern when rearranged?

**Approach.** We developed an exact calculation for the expected number of
such meetings when complete words are shuffled within each line. A second
version keeps the first and last words in place. Before using either on the
manuscript, we checked the calculation against exhaustive small examples and
a separately implemented calculation for larger examples.

**Finding.** The checks all agreed exactly. We now have a verified way to
separate a particular boundary pattern caused by the available words from
extra structure associated with their order. This is a measurement tool;
it has not yet established either explanation for Voynich.

**Limitations.** These examples contain artificial categories, not historical
writing. A result unlike shuffled words would still not identify a language,
prove grammar, or supply a translation. Line layout and other writing habits
could also affect ordering.

**Next step.** Register a separate analysis of the existing training portion
of the manuscript, preserving its transcription versions and symbol-unit
conventions. Compare observed boundary counts with both references. Do not
open protected validation or final-test text for exploratory design.

## Registered question and scope

The [protocol](../experiments/E711_EXACT_WORD_INVENTORY_NULL_PROTOCOL.md)
was registered before implementation and results. This qualifies whole-word
permutation moments, unlike E010's boundary-column partner permutations,
E022's constrained donor exchanges, E104's conditional prediction refits,
or E105's saved-loss attribution. Those results remain unchanged.

Each word occurrence has two fixed binary flags: whether its last unit is
end-preferring and whether its first unit is start-preferring. Their joint
categories are 00, 01, 10, and 11. The score counts adjacent end-preferring /
start-preferring meetings. No native preference classes were fitted here.

The production implementation computes exact rational first and second
moments and variance. It handles both free order and fixed first/last words,
including deterministic cases. Independent lines have summed means and
variances; no artificial adjacency joins different lines.

The independent oracle uses ordered edge-position events and category
assignments without replacement, rather than reusing the closed forms.
Exhaustive histograms provide another comparison. Duplicate categories are
not treated as additional distinct word orders. The fixed-endpoint model's
zero-interior case represents two fixed endpoint words; it must not be
mistaken for a physical line with zero or one word in a later adapter.

## Results

| Check | Completed result |
|---|---:|
| Scientific fixtures | 28 |
| Exhaustive category orders, lengths 0–8 | 87,381 |
| Distinct exhaustive category count vectors | 495 |
| Exhaustive moment questions: free plus four fixed-endpoint conditions | 2,475 |
| Seeded larger count vectors, lengths 9–128 | 512 |
| Larger moment questions | 2,560 |
| Total moment questions | 5,035 |
| Independently convolved multi-line groups | 32 |
| Exact finite-histogram tail-bound checks | 41,580 |
| Exhaustive moment questions with zero variance | 480 |

All rational comparisons agreed exactly, with no tolerance or variance
clipping. All requested cases completed. Tail checks verify a conservative
Cantelli bound under the declared permutation reference. This is not a
calibrated population p-value or a probability that a historical hypothesis
is true. Seeded artificial cases are not a natural-language sample.

The producer reported 8.895 seconds; its completed storage guard took
11.027 seconds, and the independent audit guard took 25.598 seconds.
external execution, source download, or reset credit was needed.

## Interpretation and research decision

**Observation:** the exact moment formulas and reference bounds passed the
registered finite controls and independent event calculation.

**Inference:** the implementation is ready for a separately registered,
source-bound training-data analysis, subject to correct projection of words,
units, and line boundaries. This does not establish the historical validity
of the permutation reference or validate any external benchmark pipeline.

**Hypothesis still open:** some observed boundary structure may be explained
by endpoint inventories, and some may require word order or line roles.
No direction or magnitude has been measured in a new native experiment.
Do not infer semantics or reopen closed similarity/power grids from this
qualification alone. This fixed artificial grid is closed.

## Reproducibility and stopping checkpoint

Inputs, code, outputs, and audit code have separate frozen bindings in
`data/metadata/E711_*.json`. Full results and independent audit are in
`results/E711/v1/`; all category orders and moment questions are retained.
The report manifest freshly checks this checkpoint's artifacts and frozen
bindings; it links older manifests without claiming a fresh byte check of
the entire historical archive. Sealing occurs after both guards close.

The latest user reply restores the stopping target to slightly below 30%
of the refreshed allowance, superseding the earlier 1% target in existing
protocol/state/goal text. The fresh account report shows 73% used / 27%
remaining. Finish this checkpoint and stop; do not start the native analysis
at this cutoff. No experiment remains running.
