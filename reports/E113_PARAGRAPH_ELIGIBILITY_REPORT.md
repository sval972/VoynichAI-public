# E113 — Conservative Canon paragraph screen loses most text

Completed 2026-09-30. Structural preparation diagnostic only; no tokenization, model, source split or native exposure.

## Plain-language explanation

**Question:** Could we avoid uncertain editorial material simply by using paragraphs with no brackets or explicit annotations?

**Approach:** We registered that rule first, checked every paragraph against its original XML fragment, and counted both paragraphs and characters. Nothing was deleted or repaired.

**Finding:** The rule keeps1,436 of2,961 paragraphs, about48.5%, but only775,679 of3,896,308 paragraph characters, about19.9%. It therefore keeps a much smaller share of the actual text than the paragraph count suggests. The retained share also differs considerably between books.

**Limits:** This screen detects visible notation, not all editorial intervention. Brackets can have different meanings; balanced brackets are not automatically safe, and unbalanced ones do not automatically prove corruption. Character counts include whitespace and are not word counts. No result here says anything about Voynich's language.

**Next:** Find the primary corpus's editorial conventions before defining a reading policy. Do not silently discard most of a source or strip brackets to obtain a larger training set. Further statistical use remains gated.

## Registered rule and denominators

[Protocol](../experiments/E113_paragraph_eligibility_protocol_v1.md); [registration](../data/metadata/E113_preregistration.json). Every E112 p element is a candidate. Heads are excluded by design. A paragraph passes this diagnostic only if its inclusive text contains none of the four literal characters < > [ ] and it has no explicit captured annotation. This is a structural screen, not acceptance of representative historical text.

All2,961 paragraphs remain in the registry, with exact source path, byte span/hash, book, character count, bracket counts, annotation IDs and exclusion reasons. Empty paragraphs would pass the literal rule but have no usable text; none occur here. No threshold or rule was adjusted after observing coverage.

| Source book | All paragraphs | Passing paragraphs | All paragraph characters | Passing characters | Character coverage |
|---|---:|---:|---:|---:|---:|
|1|273|123|585422|108045|18.46%|
|2|817|333|576990|101133|17.53%|
|3|835|368|1652894|258987|15.67%|
|4|536|326|785339|191056|24.33%|
|5|500|286|295663|116458|39.39%|
|Total|2961|1436|3896308|775679|19.91%|

There are694 paragraphs with literal angle characters,1,265 with literal square characters and one with an explicit annotation. Reasons overlap; their sum is not the number excluded. The union excludes1,525 paragraphs. The medium-certainty choice is in a heading and therefore outside this paragraph screen; it remains preserved in E112. Character denominators exclude headings and other body text and include paragraph whitespace. They are not lexical or semantic coverage estimates.

## Decision and interpretation

**Observation:** the paragraph fraction and character fraction diverge sharply. Coverage by book ranges from15.67% to39.39% of paragraph characters under the fixed screen.

**Inference:** promoting this subset to a general-purpose medical-language benchmark would require a substantial representativeness qualification. This screen preferentially retains shorter paragraphs in aggregate; it has not identified why brackets appear or what linguistic material is lost.

**Decision:** no-go for immediate normalized corpus, split or training. The source structure and provenance are now usable, but a reading-policy decision still needs primary editorial documentation. Neither automatic bracket deletion nor an adjusted eligibility threshold is justified by a desire for more data.

**Open alternatives:** a documented inclusive reading with annotations retained as metadata, a documented original/corrected-view pair, or a deliberately narrow bracket-free sensitivity control. Choosing among them requires source evidence and a newly frozen protocol. The current exclusion rule is not silently changed.

## Verification and preservation

[Independent validation](../results/E113/v1/validation.json) reparses all2,961 raw XML paragraph fragments, reconstructs literal-character and explicit-annotation decisions, checks every registry record and all five book/overall denominators. Eight fixtures cover ordinary text, both bracket families, unbalanced notation, annotations, overlapping reasons, empty text and absence of repairs. All6,858 prior unique artifact hashes remain unchanged. Raw sources and excluded paragraphs are retained.

The current research sequence also produced an [internal boundary-prediction manuscript](../papers/boundary_prediction/v0.1/manuscript.md) with plain-language explanation. That work remains adaptive development evidence and does not decipher the manuscript. Native holdouts remain computationally closed.

Next: [E114 editorial-policy design](../experiments/E114_design_brief.md). No job is left running at this checkpoint.
