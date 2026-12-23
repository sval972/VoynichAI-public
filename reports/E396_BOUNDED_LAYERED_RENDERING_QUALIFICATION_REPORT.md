# E396 — Bounded visual error expands support and ambiguity

Q1–Q4 PASS within the finite arithmetic scope. The new search preserves every supplied-shape rendering whose final union differs from the observed mask by at most a stated pixel budget. No recovered key, noise calibration, historical reading or decipherment follows.

The exact E394 model remains unchanged. This separate family allows both missing observed pixels and unobserved layer pixels. Shared extra pixels count once in the final union, even if several layers contain them. All renderings within the budget remain; the decoder does not choose minimum error, majority spelling, a supplied target or a fixed letter count. If supported spellings disagree it refuses, even when one rendering is a perfect match and another has an error.

Top alignment, fixed supplied shape geometry, first layer at x=0, positive right-extent progress and final extent equal observed width remain explicit restrictions. Templates may extend below observed height within the error budget, but cannot extend past its width. Therefore this is not a general model of missing edge strokes, variable font geometry, scaling or handwriting. Budgets 0/1/2 are our laboratory parameters, not measured manuscript error rates.

All **147,456 cases** comprise the same 49,152 small mask/key/gap combinations at three budgets. An independent oracle builds layer sequences and compares full point-set unions without producer state merging or frontier pruning. All **94,872 complete renderings**, their exact errors, counts, emissions and refusals agree. Every zero-budget result agrees with E394's preserved exact outputs. Every case has nested rendering sets as budget grows; existing renderings and their errors remain unchanged.

| Pixel budget | Blank | No rendering | Different spellings | One supported spelling |
|---|---:|---:|---:|---:|
|0|192|45,926|562|2,472|
|1|192|36,652|5,284|7,024|
|2|192|23,957|17,171|7,832|

These are deterministic support counts, not accuracy or probabilities. Greater coverage also permits more ambiguity. A unique supported spelling remains conditional on the supplied key and model. A preserved known-source counterexample makes this concrete: the true two-pixel diagonal shape labelled a is supplied as the picture, but a is omitted from the key. The remaining horizontal shape b has one missing and one extra pixel, so the two-pixel budget gives a uniquely supported **wrong b**. This disproves any universal confidence guarantee from a bounded-error unique match; it says nothing about native error rates or language.

Fifteen scientific fixtures pass, including shared extra-pixel accounting, a perfect/near-match ambiguity, missing/extra ink, origin and width limits, censoring and the wrong-unique example. All 18 route-cap and nine state-cap controls pass; 14 censored outputs refuse. State censoring gives no exact count and only a proven lower bound, while route censoring can retain a known full count without exhaustive spellings. The 2^100 alias fixture retains three zero-error routes and refuses as CENSORED.

Full graphs were retained directly for every main case: **380,295 coverage states and 421,104 admissible placements**. An independent point-set artifact audit checks placement membership, state/layer-union transitions, terminal costs, suffix counts, complete paths and agreement with the complete rendering records. No E394-style state-retention gap occurred. Compact complete records, gzip full graphs, full cap-control graphs and the counterexample remain in `results/E396/v1/`. Both guards are clean; guarded runtimes approximately 25/25 seconds. No new source image, native or protected text, network resource, GPU or Azure was used.

Passing qualifies finite bounded-union arithmetic. The next test is a separately frozen budget-one trial on E395's known printed originals, explicit one-pixel edits, missing-template and alias controls. It must retain all alternative words and source layers, identify any changes in observed extents, and preserve failed readiness. No historical/native budget tuning or source cleanup is authorized by this mathematical result.

## Plain-language explanation

**Question.** Can the overlapping-letter reader allow small visual errors while keeping uncertainty visible?

**Approach.** We allowed zero, one or two pixel differences in small artificial pictures, and checked every result with another program that directly tried the possible layer sequences.

**Findings.** The programs agreed in every case. Allowing more error admitted more possible readings and more ambiguity. With no error allowed, the new program reproduced the exact reader.

**Limitations.** The allowed errors are a laboratory assumption. If the real shape is missing from the supplied alphabet, even a unique approximate answer can be wrong. This is not yet a handwriting reader or a translation method.

**Next step.** Test the unchanged one-pixel rule on the known printed edits and negative controls before considering broader visual variation.
