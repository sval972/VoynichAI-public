# E386 — Exact sequence and partition search

The [registered protocol](../experiments/E386_EXACT_SEQUENCE_GRAPH_PROTOCOL.md) qualifies a finite computation on synthetic interval graphs. It does not identify script units or a language. Dynamic suffix counts followed by deterministic capped enumeration were compared against an independent implementation that examines subsets of edges and reconstructs chains.

## Results

Q1–Q4 PASS. All **63,145** graphs agree exactly: 59,049 graphs on nodes 0..4 with each forward edge absent/a/b, plus 4,096 on nodes 0..3 with absent/blank/a/b. Outcomes:

| Decision | Graphs |
|---|---:|
| No path | 2,640 |
| Unique nonblank route | 10,294 |
| Sequence ambiguity | 49,402 |
| Partition ambiguity with the same sequence | 601 |
| Blank route | 208 |

These deliberately enumerated graphs are not probabilities or expected manuscript error rates. All 18 cap controls agree: incomplete sets refuse, exact complete zero is distinguished from censorship, and an exactly filled cap is complete because the route count is computed first. All 14 fixtures pass, including parallel labels, identical output through different partitions, invalid inputs and the exact count 2^100 with only three routes retained.

Full graph states, sorted edges, suffix counts, complete route sets and emitted sequences are retained in [results](../results/E386/v1/independent_validation.json). The oracle imports no production solver. Producer PID 19476 exited 0 in 7.032 guarded seconds; auditor PID 13452 exited 0 in 55.928 guarded seconds; storage guards clean. No image view, download, native/protected text, model training, GPU or Azure use.

## Interpretation and limitations

Observation: the two computations exactly agree within the exhaustive finite scope. Inference: this implementation can safely distinguish a unique route from multiple partitions of the same word and from incomplete enumeration. The strict acceptance rule requires a complete search with exactly one nonblank route. It is an engineering refusal rule, not statistical confidence.

An image-to-edge builder remains unqualified. The graph's route alternatives depend on the supplied edge policy; this test cannot prove those edges exhaust all physical glyph interpretations. Direction, overlapping ink, multigraphs and paleography remain unresolved. Next register printed multi-letter controls with unforced interval boundaries and full local scores before handwritten or native use.

## Plain-language explanation

**Question.** Can our search keep track of competing ways to split a word without mistakenly calling an incomplete search a solution?

**Approach.** We tested every possible small graph in two fixed families, using two different algorithms. The graph records possible letter spans and blank steps.

**Findings.** The implementations agreed on all 63,145 cases. Some graphs produce the same letters through different splits; the reader reports that ambiguity instead of treating the spelling as proof of the boundaries.

**Limitations.** These are invented graphs, not handwritten words. We still need to test whether real image fragments generate useful, correct alternatives. A perfect search cannot compensate for incorrect image assumptions.

**Next step.** Construct known multi-letter images from the supplied printed key and evaluate every proposed interval, without using the answer to choose the boundaries or letter count.
