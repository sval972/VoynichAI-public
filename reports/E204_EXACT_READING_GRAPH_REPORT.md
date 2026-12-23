# E204 — Exact variable-length reading graph qualification

2026-10-04. Generated algorithm qualification; no manuscript/corpus input or source encoder execution.

## Result and purpose

The exact graph qualifies under all registered cases:1,022 short graphs/25,190 completely enumerated short paths,511 label-bijection comparisons, two long arbitrary-precision cases and20 source-qualified witness graphs/85 complete paths containing all56 known source plans. All18 scientific fixtures pass. Independent substring-edge/complete-path enumeration and long recurrence checks agree exactly on every node, edge, path count, component/length bound and lexical extremum.

The graph preserves alternative segmentations and plaintext streams without enumerating exponentially many streams in production. Matching codewords form edges between ciphertext positions. Exact integer calculations count labeled segmentation paths and find the smallest/largest plaintext stream. Equal extrema mean every path yields the same stream, even when segmentations differ. A path count is not the count of DISTINCT plaintext strings, a probability or a measure of semantic confidence.

The mathematical empty query has one empty path, but is explicitly not readable nonempty text. An unparseable query has zero paths and None bounds; the algorithm refuses instead of inventing replacement letters. Unicode strings are compared literally, without normalization or glyph merging.

## Long exact controls

The invented x->a / xx->b dictionary has Fibonacci path counts. The complete integers remain exact beyond64-bit precision.

| Ciphertext length | Labeled segmentation paths | Minimum components | Maximum components | Minimum plaintext length | Maximum plaintext length |
|---|---:|---:|---:|---:|---:|
| 100 | 573147844013817084101 | 50 | 100 | 50 | 100 |
| 500 | 225591516161936330872512695036072072046011324913758190588638866418474627738686883405015987052796968498626 | 250 | 500 | 250 | 500 |

The fixed bijection a<->d,b<->c changes the letter labels but preserves coverage, path counts, component/length bounds and plaintext uniqueness for every511 short query. The extremal strings are recomputed; simply permuting an old lexical extremum would be incorrect. This demonstrates a key limitation for future comparisons: syntax coverage cannot distinguish plaintext keys related by a letter permutation.

## Source witnesses and inference limits

All20 E203 glyph strings are parsed with the full canonical v2 dictionary from E201. Every one/two-token source plan remains represented; unrestricted concatenation can admit additional paths. The graph is a codebook overapproximation, not a full encoder simulator. It ignores joint deck reachability, finite retries and the probabilities of longer separator-removal chains. Exact matching therefore cannot establish the source mechanism, historical key, language or meaning.

Raw source-code variants remain in E201's input catalogs and E203's plans; equivalent glyph/plaintext graph edges consolidate for path counting. No source bytes, normalization, split roles or previous outcomes changed. The verifier shares only input records and ordinary standard-library machinery with production; it does not call the production trie/DP to obtain expected outputs. Full short path enumeration is a bounded oracle, not the production strategy.

Both storage guards finish without new events. No GPU/Azure, reset, publication, contact, manuscript/CAL/FINAL/unselected/author-test or additional language text entered this experiment. Source-derived Naibbe records retain attribution to Michael A. Greshko(2025), DOI10.1080/01611194.2025.2566408.

## Plain-language explanation

**Question.** Can we keep every valid way to split and read a ciphertext word without listing an enormous number of complete readings?

**Approach.** We made a graph of legal pieces and used exact calculations to count possible paths and find the smallest and largest resulting readings. We tested it against a method that actually lists every short possibility.

**Findings.** All tested calculations agree, including very large counts. The tool separates a unique reading from multiple readings and keeps an explicit unknown result when nothing matches.

**Limits.** A legal path only shows compatibility with a specified table. It does not show that the table is historically correct, that every path could arise from its card process, or that a letter string has the intended meaning. Renaming every plaintext letter leaves the coverage result unchanged.

**Next step.** Preregister a literal TRAIN-only manuscript compatibility inventory for the two fixed source dictionaries, keeping witnesses/spacing policies separate and all failures/alternatives visible. That can test the table's constraints; it cannot certify a translation.

[Protocol](../experiments/E204_reading_graph_protocol_v1.md), [complete results](../results/E204/v1/summary.json), long exact controls, source witness graphs, [independent validation](../results/E204/v1/validation.json).
