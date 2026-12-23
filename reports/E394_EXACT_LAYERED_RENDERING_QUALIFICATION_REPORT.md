# E394 — Exact union-of-layers search qualifies its finite arithmetic

Q1–Q3 PASS. This qualifies a restricted computational model; it supplies no recovered key, intrinsic handwriting units, historical reading or Voynich decipherment. The model can represent shared pixels without forcing exclusive letter ownership.

A supplied key defines fixed pixel shapes. The first layer starts at the observed left edge; subsequent layers are top-aligned and start at the previous right extent plus an allowed gap. Right extents must strictly advance. Every proposed pixel must be observed and the final union must cover all observed pixels exactly. Neither the expected spelling nor letter count enters search. These are our simulation assumptions, not rules extracted from LR043's historical teaching source. No tolerance, scaling, stroke removal or error correction is present.

All 256 binary 4x2 masks, all 64 ordered labelled pairs drawn from eight canonical 2x2 shapes, and three gap laws produce **49,152 cases**. An independent oracle explicitly traverses layer sequences and compares their complete unions, without the producer's coverage-state merging or early frontier pruning. All complete rendering sets, counts and spelling/refusal outputs agree.

| Qualified outcome | Cases |
|---|---:|
|Blank/refused|192|
|No exact rendering/refused|45,926|
|Different supported spellings/refused|562|
|One supported spelling|2,472|

There are **4,200 total complete renderings**, including the repeated empty rendering in blank controls. Counts across deterministic cases are not independent recognition trials or native error rates. Multiple layer placements with the same spelling remain explicit alternatives; a single spelling does not certify physical truth. Different spellings always refuse rather than using route frequency to choose one.

Fourteen scientific fixtures pass. Eighteen route-cap and nine state-cap controls include 13 censored outputs, all refused. Route censoring preserves the exact count when the graph is complete. State censoring reports a null exact count and only a proven lower bound; neither form can establish impossibility. A separate alias fixture exactly counts **2^100** renderings with only three retained routes and correctly refuses as CENSORED. Equality with the route cap is complete when the full count is known.

The original frozen runner saved all complete renderings but omitted intermediate graphs required by the retention rule. That incomplete output version, runner and audit remain unchanged. A separately frozen retention-only replay saved all 49,152 full graphs, containing **64,906 states and 48,960 admissible placements**. An independent artifact auditor checked placement membership, transitions, suffix counts and agreement with every original rendering. This repairs retention, without changing the decoder, input domain, rules or scientific outcomes. The gap and its repair are documented in `logs/E394_full_graph_retention_gap.md` and the replay freeze. Main case full graphs, original compact outputs, cap controls, huge fixture, qualification and retention audits remain inside `results/E394/v1/`. All four storage guards are clean.

The model is intentionally narrow: fixed supplied geometry, top alignment, a finite gap law, exact pixel equality and positive rightward progress. The exhaustive small domain does not guarantee performance on larger ambiguous graphs; resource censoring remains explicit. Real handwriting and imperfect source vocabularies need separate known-answer qualification. Passing this arithmetic is permission to test the model on registered controls, not evidence that historical writing or Voynich follows it.

## Plain-language explanation

**Question.** Can a program search correctly when letters are allowed to share some ink?

**Approach.** We gave it small, artificial alphabets and checked every small picture in a fixed set. Another program tried every possible sequence directly and checked whether its letters produced exactly the same picture.

**Findings.** The two programs agreed in every case. The new program can keep overlapping letters, alternative spellings and search limits visible. It refuses when the answer is ambiguous or the search is incomplete.

**Limitations.** These are tiny artificial pictures with supplied shapes. This does not show that the method can read medieval handwriting, recover an unknown alphabet or translate Voynich.

**Next step.** Try the unchanged model on the frozen printed shared-ink controls, including missing-template and wrong-key controls, before considering any historical transfer.
