# E043 — What the new evidence does and does not identify

2026-09-22. Documentary synthesis and research-direction decision; no new native statistic or model fit.

## Plain-language explanation

**Question.** We can now predict a small part of the manuscript's ending pattern, and we know how a copying program reproduces a similar pattern. What would help us understand the writing itself?

**Approach.** We reviewed the existing results, checked two already preserved primary texts, and made a bounded attempt to obtain the original generator paper. We separated things observed in manuscript transcriptions from things observed only in computer-generated text.

**Finding.** We should not assume that m is simply another shape for r. An earlier linguistic review discusses a different possibility: m could correspond to a whole ending such as iin, with exceptions. The generator uses yet another transformation, iin to im. These are distinct hypotheses, even though all can produce more m endings near line ends.

**Limitations.** None of these possible correspondences is a reading, translation or demonstrated shared sound. The full original generator paper remains unavailable through the route checked, so our novelty assessment is incomplete. Our image judgments are still source-guided, and all statistical development has used repeatedly explored training material.

**Next step.** Check a fixed set of six competing spelling relationships for adequate same-folio examples and ambiguity. A word may have several plausible counterparts; keep all of them. The goal is to prepare useful cases for a later image or context study, not to pick a winning alphabet from frequency alone. More generator variations are deferred.

## Primary-source review and access depth

The [frozen protocol](../experiments/E043_evidence_review_protocol_v1.md) limits this review to three source families. Source records distinguish access, actual passages read and exact local versions.

1. **Timm and Schinner:** the publisher record identifies the2019 online article, printed in Cryptologia44(1),2020. The full-article route returned a tool error; a public author discussion did not supply accessible paper text. Three search queries and two page-open attempts did not obtain the full paper. We therefore base technical implementation claims on the already pinned original repository, not on an unread article. [Publisher record](https://www.tandfonline.com/doi/abs/10.1080/01611194.2019.1596999).
2. **Bowern and Lindemann:** read author-preprint PDF pages16–18 and visually checked pages17–18, especially §4.1 and Table3. They contrast linguistic edge effects with writing conventions and propose possible iin/m and y/g correspondences, while noting that the conventions are not consistent. This is prior-art motivation, not our newly discovered identity. The read version is dated September8,2020, not asserted identical to the published2021 article. [Author preprint](https://lukelindemann.com/docs/annual_review_2020.pdf).
3. **Rozanova and Temerev:** re-read cached v1 §§2.10,3.9,5.3 and AppendixA.5's self-citation paragraph. Their generator comparison uses a calibrated Python port and manuscript layout template. It is not our byte-checked Java build. Their reported partial matches by both cipher and nonsemantic generator motivate discriminators beyond shared broad statistics; those numerical results are not newly replicated here. [Versioned primary text](https://arxiv.org/html/2608.17096v1).

No fourth study was substituted for the inaccessible paper. Search results mentioning other work are discovery context only, not evidence for new technical claims. Public printed examples and the two viewed PDF pages are recorded in a separate exposure ledger; no new manuscript scan or project holdout text was examined.

## Claim, evidence and alternatives

| Claim | Evidence and status | Alternative or missing step |
|---|---|---|
| Native r/m spelling relates to line position | E030 inventory and E032/E036 development prediction; E037 restricted within-base/folio reference | Statistical relation does not identify which signs share a value; typographic, abbreviation, lexical and generative explanations remain. |
| General layout preference transfers between bases | E036 fixed pooled predictor; small additional base refinement, negative folios retained | Predictive fit is not phonetic identity, and repeated development folds are not independent confirmation. |
| Known elevated writing does not dominate the measured gain | E034 one already annotated raised case; E035 omission audit | Sparse annotations do not measure all elevated writing or reject abbreviation. |
| Published generator's terminal lookup supplies most final m words | E041 exact replay:359/379 and420/439 direct last-word cases | Immediate event history does not include copied ancestry or identify a manuscript mechanism. |
| Altering the terminal lookup changes whole generated texts | E042 full removal gives zero m endings; narrower change sharply reduces m supply | Changes affect later source material and control flow; not paired-word effects or universal model-family rejection. |
| m could correspond to a longer ending | Prior-art examples in the linguistic review | Test explicit competing transformations and preserve ambiguity; do not silently collapse strings. |
| Hebrew final letters identify Voynich's language | Unsupported by this branch; LR001 separates the user's clues | Need externally grounded values, consistent linguistic decoding and unseen generalization. Word-final restrictions alone are insufficient. |
| We have established publication novelty or decipherment | Unsupported | Full closest-work review, independent scholarly assessment, release/rights work and an appropriate frozen evaluation remain. |

The machine-readable evidence file resolves12 selected numerical anchors directly to their sealed JSON values and hashes. It does not recompute the corpus or convert adaptive reference discrepancies into confirmatory p-values. No aggregate across manuscript and generator populations is introduced.

## Next decision: distinguish the proposed relationships

The next support audit will keep six separate candidate tail pairs: r/m, l/m, iin/m, iin/im, iiin/im and y/g. These are **literal spelling relationships**, not six asserted allographs. Their provenance differs: r/m is the prior project focus; l/m and iin/im/iiin/im are explicit generator paths; iin/m and y/g are review-motivated alternatives. The generator's full or/ar to om/am rule operates on internal tokens and must not be equated with every possible final r/m pair.

For example, changing the suffix iin to m and changing it to im produce different strings. Multi-character tails also overlap: a spelling can participate in more than one proposed relationship, sometimes with a different remaining prefix. Those ambiguities must be output records, not hidden choices. The support inventory must preserve original witnesses, folios, token boundaries, excluded first/short/uncertain cases and unit-boundary sensitivity.

E044 will freeze precise eligibility and a support gate appropriate to preparing image cases before computing new counts. It will not claim that the relationship with the most pairs is historically correct, fit another smoothing/context model, or loosen E031's earlier failed gate. A later visual comparison must be separately selected and registered, and remain explicitly source-guided unless independent annotation actually becomes available.

| Alternative next step | Decision |
|---|---|
| Competing-tail support and ambiguity inventory | **Next:** directly addresses an untested assumption behind a one-letter reading of the positional signal. |
| More generator interventions | Defer: the specific implementation dependence is now demonstrated; another match adds little independent manuscript evidence. |
| Repair historical terminal-form corpus readiness | Retain: valuable, but E038 fidelity/physical-unit/provenance gaps must be resolved before comparison; avoid bulk acquisition first. |
| New manuscript-image sampling immediately | Defer until usable contrasting pairs are frozen, so visual selection is not improvised from attractive examples. |
| E029 prefix lineage | Retain separately; useful implementation question, lower priority for current terminal interpretation. |
| Open main validation/test | Defer: neither explanatory family nor confirmatory endpoint is ready. |

## Publication readiness

A new [internal terminal-mechanism methods outline](../papers/E043_TERMINAL_METHODS_OUTLINE.md) complements, rather than replaces, E021's measurement-sensitivity outline. A defensible prospective contribution is the explicit chain from source-preserving positional prediction to exact-output mechanism tracing and bounded interventions, with failed controls and alternative correspondences retained. The existence of line effects, positional spelling hypotheses or generator rules is not novel.

The outline is not a submission-ready paper. The unread original article and earlier closest-artifact access gap prevent a complete novelty claim. Historical breadth, independent image/philological review and release provenance remain limited. If written as a development-only replication/methods paper, that scope must be explicit; otherwise an appropriate frozen confirmation is still needed. No author list, venue, submission, publication or researcher contact has been initiated.

## Verification and operations

Checks cover prior seals, source/derived hashes, exact12 numerical selectors, primary-version labels, reviewed passage anchors, query/page caps, exposure records and document links. They cannot certify historical interpretation or novelty. No new scientific-test count is claimed for this documentary study.

The first extraction script failed because the bundled Python lacked BeautifulSoup. Its original file is preserved; the final extraction uses the standard-library HTML parser without installing a package. The full PDF was parsed for navigation; only the declared pages were read and two rendered pages viewed. No other source result was substituted. All artifacts remain project-local; no active job, GPU or Azure requirement. Next: [E044 competing-terminal support design](../experiments/E044_design_brief.md).
