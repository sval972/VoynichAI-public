# LR023: empirical self-citation methods and the next mechanism test

2026-10-04. Methods-text review READY; figure inspection and paper-exact replication NOT_READY. No decipherment, language, author count, chronology or meaningless origin established.

## Primary copies and access

The bounded [protocol](../literature/notes/LR023_self_citation_empirical_methods_scope.md) preceded access. Six retrievals and two cached finds, zero queries/downloads; budget closed. Exact returns, including truncated excerpts, remain in retention manifest. Linewise reassembly covers 94/106 public lines; consultation map records origin. This is rendered author-manuscript text, not original PDF bytes, visual figures or the publisher's version of record.

## Attributed 2020 methods summary

[Timm and Schinner, generating algorithm](https://www.academia.edu/39257842/A_possible_generating_algorithm_of_the_Voynich_manuscript) identifies DOI 10.1080/01611194.2019.1596999, a 2019-06-13 compilation and 2019-05-25 publication; textual pagination ends at 18. It uses Takahashi EVA tokens, edit-distance-one word networks, degree/frequency descriptions and mean token edit distance by line separation. Section ordering is selected using vocabulary frequencies. Copying selects previous words, applies substitutions, prefixes, combinations or splits, and includes layout rules; initialization uses a manuscript line. Its approximately 10,000-token example is compared with manuscript statistics; Alice supplies one proximity comparison. The paper describes unconditional n-gram entropies, length distributions, Zipf plots and bit-walk fluctuations. It reports a parameter scan and acknowledges quantitative mismatch. GitHub and Zenodo are cited, without identifying our later pinned commit as the exact presented build.

## Attributed 2024 methods summary

[Timm and Schinner, text creation hypotheses](https://www.academia.edu/104054256/The_Voynich_manuscript_discussion_of_text_creation_hypotheses) identifies DOI 10.1080/01611194.2023.2225716, a 2023-08-02 compilation and 2023-07-19 publication; textual pagination ends at 16. It uses raw token-frequency folio vectors and ordinary cosine similarity. Figure 1 ranks all 5,151 unordered pairs from 102 folios; Figure 2 is a labeled heat map. The smooth rank curve is interpreted as continuous evolution. Other comparisons include two Latin samples, positional replacement counts and a periodic letter-to-word cipher example. It critiques selected conference arguments and treats the earlier generator as illustrative rather than a complete account of all observed statistics. No new parameterized generator is presented in this consulted text.

## Assessment and implications

**Observation:** the sorted-pair statistic is now identified sufficiently to relate it to [E276](E276_RANKED_SIMILARITY_ORDER_REPORT.md). Ordinary nonnegative cosine and its square have the same rank ordering. E276 preserves the exact distinction: the global ranked collection loses page identities/order, whereas a labeled matrix retains them. Our control is not a numeric reproduction of either published figure. Smoothness can bear on the separation of a specified mixture; it cannot alone locate a temporal sequence. A classifier need not require disjoint vocabularies or an abrupt threshold in pair scores.

**Inference:** choosing an ordering with a word-frequency score and then observing a gradient in that score supplies no independent chronological evidence. A second physical or historical ordering constraint would be needed. Likewise, a connected edit graph is compatible with multiple processes. A network's degree/frequency relationship needs matched vocabulary size, alphabet, unitization, word-length and sampling controls before serving as an origin discriminator. A bit-walk statistic also requires a frozen symbol encoding; changing that encoding changes the tested object.

The claims in these copies remain attributed. They neither establish that the text is meaningless nor establish that it carries a recoverable message. Absence of a full replication specification in consulted text is not a claim about every supplementary asset or later version. Algorithmic examples demonstrate feasibility within their settings; historical identification needs independent evidence.

**Existing project evidence:** [E024](E024_GENERATOR_READINESS_REPORT.md)–[E028](E028_PREFIX_TRACE_REPORT.md) already preserve the pinned repository audit, restricted build, byte-exact replay, matched old training comparison and prefix-branch census. E027's edge-dependence mismatch remains. Its two seeds do not characterize the entire model family, and the manuscript-derived rules/seed prevent treating that fit as untuned discovery. We will not rerun a simple entropy grid or quietly adjust it to the benchmark.

## Research decision

The chronological registry closes the deferred E029 brief through [E067](E067_PREFIX_LINEAGE_REPORT.md) and [E068](E068_PREFIX_ABLATION_REPORT.md). Immediate proposal chains were resolved, and the single-branch intervention did not close the broad mismatch. Preserve that closure; do not repeat the trace or retune that branch. The initial unsealed review draft missed these later entries; its archived version records the scheduling error. The primary-source gap identified by E069 is now narrowed to visual figures, exact supplementary version and paper-specific reproduction.

Next assess a restricted unknown-system discriminator using the complete existing controls, rather than reopening the closed rule grid. Native family mismatch, unsuccessful reader/refusal tests and known-source historical recovery remain constraints. Freeze the mechanism and independent recovery criterion only after checking whether the same control has already run. The objective is a test that can fail an attractive interpretation, not another resemblance score presented as a reading.

Documentary folios and broad ranges encountered are recorded in exposure log. Future native protocols must union those exclusions with earlier exposure, while preserving completed studies and original splits. No local protected or manuscript-wide text statistics were computed.

## Plain-language explanation

**Question.** What does the proposed copying explanation actually demonstrate, and what should we test next?

**Approach.** I read the accessible paper text and compared the methods with our completed software experiments. Missing visual checks are recorded.

**Findings.** A program can imitate some patterns without explaining what a book means. Our experiments already found a mismatch in the particular version we built. We also showed that a list of similarities can lose the information needed to identify page order.

**Limitations.** We have not reproduced all published results, ruled out all copying processes, or obtained a reading. The two software runs cover only two fixed settings.

**Next step.** Preserve the completed rule tests and choose a new test of an unknown writing system against alternatives. A successful test must help recover information, not merely imitate patterns.
