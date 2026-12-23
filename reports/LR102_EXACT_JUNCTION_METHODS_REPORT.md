# LR102 — What the documented junction method actually supplies

16 October 2026. Documentary methods review, complete and closed. This is not
a Sanskrit implementation, corpus experiment, translation, or native-language
identification. E724–726 results and their closed grids remain unchanged.

## Plain-language explanation

**Question.** Our simple rule learner did not predict any of the changed
Sanskrit examples correctly. What would a better, established approach need?

**Approach.** We obtained one specific research paper, preserved its exact
bytes, read the relevant definitions and limitations, and checked six complete
page images where notation or examples mattered. We did not download a new
dictionary or train another model during this review.

**Finding.** The established approach combines a dictionary with explicit
rules for how adjoining words change. It works backward from the joined
result to possible dictionary words. A successful analysis can still have
several readings; grammar and meaning require additional checks. This explains
why matching a few character changes is much easier than reading a document.

**Limits.** The paper does not provide the complete Sanskrit rule inventory
or every piece of the compiler. Its units represent sounds, whereas our recent
tests used written characters. We have not established either the sounds or
language of Voynich. This review therefore improves the design of a control;
it provides no evidence that Voynich is Sanskrit.

**Next step.** First verify a small, exact implementation of the paper's
stated relation, including its failure cases. A decoder must distinguish a
unique answer from several possible answers, and must reject rules whose
contexts were destroyed by another rule. Qualifying that mechanism is separate
from testing a natural-language dictionary or the manuscript.

## Source, version, acquisition and actual reading

Fixed source: Gérard Huet, *A Functional Toolkit for Morphological and
Phonological Processing, Application to a Sanskrit Tagger*,
[author-hosted PDF](https://gallium.inria.fr/~huet/PUBLIC/tagger.pdf).
One GET returned HTTP 200 and a complete 389230-byte, 41-page PDF, SHA256
`47b849c99dd59dea87b0ba86db48bcbe37d08f7203d8a16ab2f772c790dedf55`.
The first page says it is under consideration for publication. HTTP
Last-Modified is 19 April 2004; that is a server timestamp, not proof of the
text's revision date. LR101 established the final 2005 journal identity, but
byte/content equivalence to that edition is UNKNOWN. The PDF's paper license
has not been established by Zen's software license advertisement.

Actual complete nonempty text reads: PDF pages 1, 2, 4 and 19–40, or 25 pages.
Earlier truncated tool returns are excluded as evidence of reading. Six
150-dpi full-page images were viewed once each: 1, 4, 20, 21, 30, 39. No new
native image, protected text, lexicon, code archive or live service was opened.
The complete proof was not independently verified; Figure 2 was not visually
reviewed. The source claim ledger contains 16 page/line-anchored statements.

**Selection qualification.** The page list was fixed before rendering and
the six-view cap was respected. Its topic labels are broader than the protocol's
strict first-occurrence wording: page 21 is the first diagram rather than the
first concrete rule; page 30 is the first application output, although ambiguity
is discussed earlier. This deviation is preserved, with no additional views.

## What the source establishes as a method

The formal alphabet consists of positive integer units representing phonemes;
transliterations and Unicode spellings are conversions (p4). Thus a window of
two Unicode code points in E724 cannot be interpreted as two phonemes in this
paper. The author's scheme is a relation with lexical constraints, rather than
a learned character edit mask. [Source, pp4, 20–22](https://gallium.inria.fr/~huet/PUBLIC/tagger.pdf).

For a rule `[x]u|v -> w`, `u` is an outgoing suffix, `v` the next word's prefix,
`x` a retained left context, and `w` the emitted replacement. Terminal rules
have empty `v`; an optional empty rule permits unchanged joining. Each lexicon
word must have the exact decomposition `z_j = v_(j-1) s_j x_j u_j`; its output
piece is `s_j x_j w_j`. Concatenating those pieces defines a **parallel disjoint**
analysis, including terminal treatment. It does not license sequential rewrites
that consume the same material twice. [Source, pp20, 34–35](https://gallium.inria.fr/~huet/PUBLIC/tagger.pdf).

The author's segmenter needs a supplied inflected-form lexicon and relevant
rules; inverse analysis can be ambiguous. Correctness and termination are
conditional: strictness excludes empty lexical words and cancelling nonterminal
rules, and weak non-overlap prevents a consumed incoming prefix from invalidating
a later retained context. The explicit small counterexample on p37 demonstrates
why that qualification matters. Enumeration order affects which solution appears
first, not which analyses the declared exhaustive method admits.
[Source, pp21–22, 29, 35–38](https://gallium.inria.fr/~huet/PUBLIC/tagger.pdf).

The author reports 2802 rules, 2411 contextual (p33), but omits the full matching
service details and table-generation process (pp24, 34). Semantic exceptions,
grammatical ambiguity, short-word overgeneration and unknown words require more
work. The stated classical-Sanskrit non-overlap discussion includes a short
preverb exception requiring extra lexical/phantom machinery not developed here.
The p30 statement that verbs are untreated sits alongside verb analyses and
broader support on pp31–32; that editorial tension remains unresolved. We do not
infer a complete runnable historical release from this text.
[Source, pp24, 30–34, 38](https://gallium.inria.fr/~huet/PUBLIC/tagger.pdf).

The paper distinguishes external joining from cascading internal morphology
and explicitly lacks an inverse internal analyser. Its conditional completeness
is relative to its lexical system. Neither semantic translation nor recovery
of an unknown alphabet follows from that theorem.
[Source, pp38–39](https://gallium.inria.fr/~huet/PUBLIC/tagger.pdf).

## Consequences for this project

**Observation:** E725's fixed predictor scored 320/356 for context rules versus
324/356 identity, and correctly predicted 0/32 changed cases. E726 attributed
those failures without changing the predictions. **Inference:** the tested
learner does not establish a usable junction encoder. Those outcomes cannot
reject this paper's richer, lexicon-dependent method, Sanskrit, or an Indic
connection to Voynich.

**Proposed separate control:** implement the exact finite, one-step lexical
relation with supplied finite rules. Check forward/inverse consistency,
ambiguity, terminal rules, context-overlap rejection and resource censoring.
Use explicit artificial unit systems and source-derived counterexamples first;
do not call these new empirical Sanskrit evidence. The full language rule
inventory, trustworthy phoneme conversion, dictionary provenance and blinded
natural-language performance remain independent gates. No new DCS flag meaning
was established here. No native hypothesis is promoted.

## Reproducibility and failures retained

Installed Poppler lacks `pdftotext.exe`. Two original extraction attempts
failed before body extraction. A pre-body amendment selected installed pypdf
with Poppler metadata/rendering; the earlier PATH explanation is explicitly
corrected. Literal per-page extractions and separately bound readability
derivatives remain distinct; the latter collapse horizontal whitespace and
trim lines only for reading this article. Indic extraction is unreliable, so
page images were used for the selected notation checks.

Two claim-recording assertions failed on phrases split across source lines;
the original scripts/logs and completed read/view receipts are retained. V3
corrects the anchor substrings without changing claims or repeating views.
The independent mechanical audit checks acquisition bindings, all 41 page
derivatives, anchors, six PNG dimensions and scope records. It does not certify
the author's proof or linguistic conclusions. All guards reported no disk
events. Raw bytes, failures, amended code and outputs are retained locally.
