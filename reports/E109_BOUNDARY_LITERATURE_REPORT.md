# E109 — Boundary prediction: primary literature and limits of novelty

2026-09-30. Bounded source review after E103–E108. No new manuscript experiment.

## Plain-language explanation

**Question.** We found that the end of one apparent word helps predict the start of the next. Is this new, and does it tell us how to read the manuscript?

**Approach.** We checked earlier researchers' papers, compared their questions with ours, and retained exact source versions. We separated measurements from suggested explanations.

**Finding.** The broad pattern is well known. Earlier work also highlights transcription pair y/q and weaknesses in specific copying simulations. Our useful addition is a controlled account of prediction: which comparisons are fair, how improvements and losses cancel, and how much a small local rule predicts.

**Limitations.** Relationships between transcribed shapes do not identify sounds, a language, or a translation. Our latest models were designed after examining earlier training results. One relevant article remains unavailable in full; a bounded review cannot establish publication novelty.

**Next step.** Prepare an internal methods synthesis that credits earlier work, links numerical claims to evidence, and lists what is needed before prospective evaluation or publication.

## Scope and provenance

The [protocol](../experiments/E109_boundary_literature_protocol_v1.md) allowed four targets and two cited follow-ups. Acquisition closed after seven search queries, five page opens and six direct HTTP attempts, retaining 2,045,102 response bytes. Failed responses remain labeled failures. Twelve selected pages were rendered and visually inspected, not every source page.

The source registry, 20 anchors, eight claims, access log, and public exposure record preserve provenance. Compact web logs were reconstructed immediately after calls because full-result shell logging failed; timestamps describe log writes, not exact access starts. No external code or corpus was executed or extracted. Only article TeX was selected from the retained archive. Public examples and aggregate claims were discovery exposure, not fresh native confirmation.

## Prior findings and their implications

| Source/version read | Evidence | Consequence |
|---|---|---|
| Currier, 1976 papers, Guy/Reeds 1992 transcription | PDF pp. 5, 10, 19 describe ending/next-initial restrictions, especially Biological B, and competing interpretations. | Boundary dependence is old evidence. Legacy glyph labels remain distinct from EVA. The original seminar scan was not verified. |
| Reddy–Knight 2011 | PDF pp. 5–6 compare cross-validated prediction from preceding endings with whole-word prediction. Table 5 reports relative accuracy improvement. | We did not invent predictive boundary testing. Accuracy improvement is not loss in bits. |
| Smith–Ponzi author preprint, July 2018 | PDF pp. 4–6 compare witnesses and varieties; pp. 14, 16 give natural-language comparisons and an earlier generated-text mismatch. | Witness robustness, y/q enrichment and a copying-sample mismatch are prior art. Expected-pair counts and RMS deviations differ from our conditional prediction tests. |
| Bowern–Lindemann, September 2020 preprint | PDF p. 19 discusses y before qo in B and possible grammatical interpretations. | qo and q are distinct events. A usual predecessor and a marginal association are different claims. Two witnesses do not establish replication across varieties. |
| Rozanova–Temerev, arXiv 2608.17096v1 | PDF pp. 4, 10, 28, 30 describe local edge information, a major y/q contribution and concrete imitation controls. | The broad structural story closely overlaps ours. A narrow methods contribution needs explicit justification. |
| Timm–Schinner, online 2019 / volume 2020 | Publisher response 403; bibliographic identification and separately retained code only. | Full article access remains a gap. Code verification is not full article replication. |

Primary sources: [Currier](https://www.voynich.nu/extra/img/curr_main.pdf), [Reddy–Knight](https://aclanthology.org/W11-1511/), [Smith–Ponzi](https://agnosticvoynich.files.wordpress.com/2019/06/glyph-combinations-across-word-breaks-in-the-voynich-manuscript-preprint.pdf), [Bowern–Lindemann](https://lukelindemann.com/docs/annual_review_2020.pdf), [Rozanova–Temerev v1](https://arxiv.org/abs/2608.17096v1), [Timm–Schinner](https://doi.org/10.1080/01611194.2019.1596999). Published versions are not assumed byte-identical to author preprints.

## Comparisons that must remain separate

E103–E108 measure predictive log loss under explicit smoothing, fitting budgets and source-group separation. A raw gain can be negative while exceeding conditional shuffled references, as E104 shows for English. Expected-pair enrichment and shuffle-corrected mutual information are not numerically interchangeable with that gain. Reference shuffles are conditional tables, not necessarily self-consistent generated texts.

The closest 2026 study uses within-line whole-token shuffles and native layout templates for several controls. Our broader controls retain their own source groups; our distance comparison holds target observations fixed. Design differences constrain interpretation rather than establish automatic superiority.

The 2026 Python port **includes** a preference tied to previous internal dy. It is not missing the branch studied in E067–E068. It calibrates copying/replacement behavior and uses a manuscript layout template. Our pinned original-Java trajectories, that port, and Smith–Ponzi's earlier sample are separate objects. One mismatch cannot reject all copying processes.

The y-before-qo statement and y/q associations in different varieties concern different events and corpora. Neither contradiction nor generality follows without harmonizing definitions. We have not done that. Pooled IT/ZL results cannot substitute for a Currier A/B analysis.

## Revised research position

**Observation:** sealed runs provide conditional reference ranks, conserved signed loss attribution, a normalized compact q-event predictor, and a matched adjacent-versus-second-neighbor comparison. Specific fixed generator trajectories fail to match the local gain.

**Inference:** an internal methods note is justified. Publication novelty is unresolved.

**Hypothesis:** the local relation may constrain future generative or linguistic models. Its historical cause is unassigned. Structural fit is not translation.

**Closed for now:** native pair selection, lag/smoothing tuning, generator-rule tuning, and local-score acceptance thresholds. Reopening needs a separately registered scientific reason.

**Open:** full copying-article access, independent assessment of the methods contribution, credible historical controls, variety-specific transport under an exposure-aware plan, and a prospective frozen native evaluation. Main validation/test text remains computationally closed. Reused development folds are adaptive evidence.

## Verification and next deliverable

The [verifier](../tools/verify_boundary_literature.py) rechecks source hashes, 108 PDF-page extractions, the single archive member, all 20 anchors, claim references, acquisition limits and the 12-page visual-review record, alongside 6,724 prior artifact hashes. Same-engine extraction replay cannot certify source interpretations. See [validation](../results/E109/v1/validation.json).

Next: [E110 internal synthesis](../experiments/E110_design_brief.md). No publication or researcher contact is authorized.
