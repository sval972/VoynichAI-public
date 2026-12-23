# E709 — What a boundary-information residual measures

## Result and significance

All 23 fixtures, 4,592 finite-count questions and 25,317 distinct word permutations pass independent checks. The count grid includes every nonzero 2×2 count table with entries 0–3 under every binary row/column class map, plus 512 seeded larger tables. These are mathematical controls with artificial symbols, not observations of Voynich text.

For deterministic coarse labels C=f(X),D=g(Y), the qualified identity is:

I(X;Y) = I(C;D) + I(X;D | C) + I(C;Y | D) + I(X;Y | C,D).

Consequently, subtracting class-level information leaves both mixed class/identity terms and the final conditional within-fixed-class term. In 2,010 of the finite questions that residual exceeds the final conditional term. This count describes the registered grid, not a prevalence estimate or manuscript effect.

|Artificial construction|Total information|Class information|Mixed-term sum|Within fixed classes|
|---|---:|---:|---:|---:|
|Coarse X label determines Y identity; Y label constant|1 bit|0|1 bit|0|
|Mirrored mixed case|1 bit|0|1 bit|0|
|Shared two-level diagonal structure|2 bits|1 bit|0|1 bit|
|Independent uniform population|0|0|0|0|

The mixed-only construction is a counterexample to interpreting every total-minus-class residual as purely within-fixed-class conditional dependence. It does not show that any published implementation computed its declared residual incorrectly; the meaning attached to that quantity must be checked separately.

## Permutation and sampling controls

Across all 25,317 distinct permutations of 32 artificial word lists, the exact word multiset, symbols, within-word bigrams and initial/final counts remain invariant. Boundary-pair counts are allowed to change. Boundary mutual information changes across orderings in 26 lists; the other lists do not contradict that possibility. The fixed ax/by/az example has 1 bit, while by/ax/az has 0, with identical word and endpoint inventories.

Thus a deterministic classification derived solely from those preserved marginal counts must itself remain unchanged under an exact word permutation. A transition-based measurement can change. Neither outcome identifies a historical writing process. A resampler that is supplied genuine words already inherits their internal structure; that is different from explaining how the words were originally produced.

A separate closed-form control distinguishes population and finite-sample information. Uniform independent binary variables have zero mutual information, but a possible two-observation diagonal sample has a plug-in estimate of one bit. Nonzero empirical information alone is insufficient to establish a non-independent generative mechanism. No bias correction, manuscript null distribution or significance threshold is estimated here.

## Verification and scope

The producer calculates probability-ratio terms directly within conditioning groups. The independent oracle calculates joint entropies and their chain differences; a separate word-count implementation reconstructs every retained permutation. Maximum term disagreement is 2.64×10^-15 bits; maximum chain discrepancy is 1.67×10^-16, below the frozen 10^-11 tolerance. No values are clipped to zero or selected after results. All requested cases finish; raw JSONL output is 6,789,193 bytes and the producer body takes about four seconds locally. Timings are descriptive. Storage guards clean.

The protocol, code and outputs were frozen at their declared stages. The old planning draft and earlier reports remain unchanged. No native corpus, protected text, external implementation, image, training, GPU, Azure, researcher contact, publication or reset is involved. Public native examples from LR091 remain quarantined. The information identity is standard mathematics; no novelty claim is made for it.

Next register a bounded, read-only review of the selected paper-linked implementation. Pin the source version and inspect its actual information terms, tokenizer, shuffle behavior and shape criterion before deciding whether a reproduction would be meaningful. This result qualifies our own interpretation tools; it is not a verified external error or a decipherment.

## Plain-language explanation

**Question.** When a measurement finds “extra information” between characters, what does that extra amount actually tell us?

**Approach.** I used small artificial probability tables where every part can be calculated separately, then checked them with a second implementation. I also rearranged artificial word lists in every possible order.

**Findings.** The leftover information can combine several kinds of clues. Word shuffling preserves the words and their starting/ending character counts, while changing some relationships between neighboring words. Small random samples can also appear informative by chance.

**Limitations.** These checks contain no Voynich text and do not establish that another researcher's calculations are wrong.

**Next step.** Inspect the published code to identify exactly what it measures before using its benchmark in our research.
