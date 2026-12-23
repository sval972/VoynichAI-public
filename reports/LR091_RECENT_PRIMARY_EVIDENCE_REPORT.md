_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR091 — A recent structural benchmark lead, with interpretation questions

## Primary reading and scope

Christophe Parisel's [arXiv record](https://arxiv.org/abs/2604.19762) identifies a first submission in March 2026 and version 2 in June. The [HTML body](https://arxiv.org/html/2604.19762v2) displays an August date. The discrepancy is retained; a rendering-date explanation is possible but unverified. No journal publication or peer review is established here.

The paper compares directional/boundary statistics and tests two generator classes. It reports that a word-level Markov model reproduces the directional combination, so that combination is not diagnostic. Its tested generators fail a joint signature criterion; the author explicitly leaves broader language, meaningless-generation and cipher hypotheses open. Code is linked but unexamined. [Primary methods/results](https://arxiv.org/html/2604.19762v2).

The bounded review read returned HTML lines 0–280 and 294–514, not the missing interval or every rendered figure. Official metadata was also read. Two searches and three page retrievals are retained; the remaining query allowance is closed unused. No PDF, repository, data, code or image was downloaded or executed. This is selected primary reading, not a replication or comprehensive novelty review.

## Questions to resolve before adopting the benchmark — our inferences

**Information decomposition.** Subtracting coarse-class information from total information defines a residual. Interpreting all of that residual as dependence within fixed classes requires care. For variables X,Y and deterministic coarse labels C=f(X),D=g(Y), the chain rule gives:

I(X;Y) = I(C;D) + I(X;D | C) + I(C;Y | D) + I(X;Y | C,D).

Thus the total-minus-class residual can include both mixed class/identity terms as well as the final conditional term. Clarify which quantity the implementation measures before adopting an interpretation. This is a mathematical reading question, not a claim that the author's arithmetic is false.

**Marginal signatures versus transitions.** Reordering an unchanged multiset of words leaves its within-word strings and initial/final symbol counts unchanged. Boundary-pair associations can change. A source-free shuffle check can establish exactly which proposed metrics are invariant without examining any native text. Preservation by a memorizing/resampling model would not explain historical production, either.

**Operational definitions.** Reconcile the declared tokenization, reported inventories, shape acceptance rule and calibration scope against the implementation before transferring thresholds. The displayed criterion admits non-plateau shapes, while parts of the interpretation emphasize failure to achieve a Zipfian shape. Resolve that distinction rather than importing a pass/fail label. [Definitions and qualifications](https://arxiv.org/html/2604.19762v2).

These questions motivate the [unregistered source-free draft](../experiments/E709_BOUNDARY_INFORMATION_QUALIFICATION_DRAFT.md). No new experiment has run, no code has been retrieved, and no inconsistency has been elevated into a verified external error or an identification of the manuscript's language. A later source-code review needs its own scope and exact version retention.

## Exposure and research decision

The public paper contains whole-manuscript aggregate numbers and glyph examples. They are quarantined as PUBLIC_DOCUMENTARY_DISCOVERY: no fresh native feature calibration, corpus aggregation, key selection or validation/test evaluation may use them. The exposure record preserves the read ranges and limitation. No protected local manuscript text, new image or project test partition was opened. No source's numbers become our reproduced results.

The useful next question is whether the proposed measurements support their intended interpretation on cases with known probability distributions. This is more discriminating than another generic key-fit control. After qualification, consider a separate implementation/source audit; only a subsequent frozen training-only protocol could test manuscript relevance. Existing closed image/model grids stay closed. No GPU/Azure, publication, contact or reset.

## Plain-language explanation

**Question.** Does recent research offer a stronger way to test how Voynich text was produced?

**Approach.** I checked a selected recent primary paper and separated its method from its reported conclusions.

**Findings.** It offers a potentially useful benchmark. Some definitions and interpretations need checking before we use it.

**Limitations.** We have not reproduced the study, established an error in it, or obtained a reading of Voynich. Public manuscript examples in the paper stay outside our own protected evaluations.

**Next step.** Check the mathematics and measurement behavior on small artificial examples, then decide whether a source-level reproduction is warranted.

Retention note: the first scope checker expected the visible response to end at line279 and used line-start matching. The retained representation also includes blank line280 and concatenated line markers. The corrected checker uses every explicit marker; no extra source retrieval occurred. The original checker and failure log are retained.

