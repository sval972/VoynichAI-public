# E1361 — Local line order at fixed glyph-length inventory

Cycle 58 block 1. Register before numeric readiness passes.

## Bounded decision

1. Compare actual neighboring line lengths with exchangeable order within each conservatively verified run. This isolates local ordering from shared group extent. Select.
2. Fit a new sharing strength for the word-count rate. E1360 distinguishes where the fixed law helps, and a new strength would mainly tune the same comparison. Park.
3. Resume physical wrap with the earlier image panel. E1146 closed that exact panel at its paragraph gate. Park.

E1115 measured word count on disjoint four-line blocks and fixed marked slots. This test uses nonspace glyph counts, maximal E1190 verified runs and every admitted link. E1190 compared hidden spelling profiles, not the order of glyph counts. E1360 isolated group-level extent but its law is exchangeable within groups. E1264 concerns the order of words inside one line.

## Comparison

Retain each maximal conservative same-page run, including singletons. Supply its multiset of labeled line lengths to both explanations. An exchangeable run orders its labels uniformly. The expected sum of absolute differences along its edges is twice the sum of absolute differences across all unordered pairs divided by the run's size. Local smoothing predicts a smaller observed sum. Local alternation predicts a larger one. This also detects gradual extent changes and cannot distinguish them from other smooth processes. Reversing order has no effect.

Compare expected minus observed absolute glyph difference per link, aggregated within each linked group and then averaged across linked groups. Keep singleton and two-line runs, with exact zero information from two-line runs. Retain all unlinked group identities separately. Before scores require at least 100 links in 15 groups and 40 links in 10 groups in runs of at least three lines with nonconstant lengths, in both views. If either fails, report support only. Generate 2,000 paired group bootstrap draws with seeds 1361000/1. Label LOCAL_SIMILARITY if both means exceed one glyph and both lower endpoints exceed zero. Mirror for LOCAL_ALTERNATION. Otherwise UNRESOLVED. No post hoc change of distance, run, length, paragraph scope or groups.

## Inputs and audit

Only the corresponding two sealed numeric E1190 readiness outputs per phase. No emission likelihood use. Verify TRAIN role, fold, page, source-index uniqueness, archived chain membership, one-step geometry and matching line/group/link totals. Use direct unordered pairs versus independently sorted prefix sums for the expected distance, rebuild chains with the existing separate E1190 methods, and test against exhaustive labeled permutations of invented runs. No raw or protected text, source retrieval, images, model fits, generation, or old verifier runs. One verified read per permitted file, four total, 60 seconds and 4 MiB decoded input/output per phase. Keep exclusive journals, original partials and close unused passes after failure.
