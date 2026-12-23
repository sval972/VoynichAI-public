# E1163 — Early word size and line word count do not separate in this TRAIN test

31 October 2026, cycle14blocks5–6 (preparation, native/audit).
NEGATIVE_PREFIX_COUNT_ASSOCIATION; independent exact score audit PASS.
Frozen packet commit6cb83c7274. No fitted hidden-state model or protected access.

## Plain-language account

**Question.** Could a process choose a line's word count independently and then
make words in the same way regardless of that count? Such a process predicts
that the second word's size does not depend on how many words the line contains.

**Approach.** Use existing training records containing word lengths, with all
glyph names and the entire first word absent. Compare second-word length with
the full word count within each literal page. Keep every line and compare the
observed pairing with1999 randomized pairings per transcription. Freeze the
word position, association measure, practical margin and decision beforehand.

**Finding.** Lines with more words tend to have a shorter second word in both
transcriptions. Within-page correlations are−.136462 and−.144301. Both exceed
the frozen absolute.10 margin with conditional two-sided ranks.001 and.0005.
An independent centered calculation reproduced the observed scores, every
random pairing, all reference scores, exact moments and attainable limits.

**Why it matters.** A word generator that ignores total line word count has a
testable restriction, regardless of its hidden-state size. This result gives
a reason to park that standalone explanation before spending effort fitting it.
A generator whose content or stopping rule depends on line extent remains
possible. Adding hidden states alone would not remove the independence premise.

**Limitations.** This is a modest association in repeatedly studied TRAIN data,
under page-conditional exchangeability. Selection, paragraph or line position,
layout, content and source conventions could produce the association. Every
joint probability can be factored count-first if words may depend on that count;
causal sampling order is not excluded. EVA character counts are not physical
widths, sounds or interpreted words. The two transcriptions share a manuscript.
This tests one linear association, not general independence or a complete
production law. No certified intermediate breakthrough, language or meaning.

**Next step.** Review the six-block cycle, then freeze a transport of this SAME
word2/count endpoint within the already authorized reused-VAL source boundary.
Those pages are reused, not pristine confirmation. No word-position/reference/
margin rescue of this TRAIN grid. A positive transport would motivate a distinct
content-dependent line-termination mechanism rather than another uncoupled fit.

## Prospective evidence

[Protocol](../experiments/E1163_PREFIX_COUNT_SEPARABILITY_PROTOCOL.md),
summary,
audit. Positive signs would have supported the
registered positive-association outcome; absent conjoint evidence would have
left this obstruction unsupported. Both observed results are negative.

|View|Lines / literal pages / physical groups|Score-mutable lines / pages / groups|Within-page r|Descriptive slope, EVA units per extra word|Two-sided rank|Attainable r interval|
|---|---:|---:|---:|---:|---:|---|
|ZL EVA|682 /87 /43|662 /70 /42|−.136462308|−.102144543|.001|[−.820128,.815222]|
|IT EVA|1575 /96 /45|1562 /86 /44|−.144300587|−.115029225|.0005|[−.853938,.854889]|

All2257lines/88source-view physical groups preserved, including20ZL/13IT
positions in pages with no mutable score. The r pools page-centered covariance
and variances, weighted by observed line opportunities; it is not an equal-group
mean. No per-page significance hunt, alternative word or second endpoint.

Integer scale D=lcm(page sizes) makes centering and ties exact. The reference
conditions on each page's K and L2 multisets and uniformly permutes L2 occurrence
labels. Duplicate lengths remain distinct donor occurrences. The inclusive
Monte Carlo rank includes the original in denominator2000 and cannot be zero;
it is not an enumerated permutation p or a population uncertainty interval.
Reference moments and rearrangement extrema are analytical and independently
checked. No shuffled complete text or physical line-capacity estimate is claimed.

## Provenance, correctness and closure

Only two E1155 minimal length-frame outputs, exact known hashes from the parent
freeze, were read once each in producer and auditor. Both history lookups were
UNKNOWN_IN_INDEX_COVERAGE, followed by manual completed-scope review; neither
unknown status nor derived status means new or independent evidence. Original
source_index/locus/page/group/fold/path/SHA, full noninitial length lists, TRAIN
role, original splits and other-fold fit exclusions were retained and validated.
Original glyph strings, first words, E1150 prediction bodies, raw/teacher/E007,
images, STA, VAL, FINAL and provider TEST were not opened. No fit occurred.

Eight source-free tests covered exhaustive duplicate-valued references, exact
mean/variance/extrema, pair-difference identities, singleton/constant support,
balanced independent and capacity8renewal controls, threshold/tie decisions,
RNG/score replay, malformed roles/lengths/identities and exclusive pass markers.
Projection validation and RNG API are shared in the two native branches;
the auditor uses independent centered-integer/Fraction covariance rather than
the producer's dot-product-minus-means formula. Source-free exhaustive controls
also test both against direct enumeration; no claim of fully independent tools.

Invented full-frame forecasts16.319s producer/15.375s auditor and2,507,600bytes
compressed references passed the240s admission gate. Actual native11.102s and
audit5.943s, hard300s/32MiB unchanged. All3998reference draws and exact scores
audited, no censor, original failure or repair. Four NEW aggregate TRAIN passes
CONSUMED/CLOSED0. Old E1155/E1157 and every original source/protected scope
remain closed unchanged. New projection/statistic/reference/margin/source grid
is CLOSED; no after-the-fact word/threshold/page/conditioning/seed rescue.

Prior E1118 two-class succession failure stays closed, and no added-state fit
was run. E1139 amount-given sampler stays parked without optimization. This
different necessary-prediction test supplies neither language evidence nor a
repair of earlier production/copy/cache/profile failures. Literature novelty
has not been assessed; meeting a registered internal margin is not a breakthrough.
