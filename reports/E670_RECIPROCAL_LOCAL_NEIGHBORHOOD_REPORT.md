# E670: thousands of local agreements survive whole-line disagreement

## Plain-language explanation

**Question.** Can we corroborate local recorded passages across the two
transcriptions without requiring their complete lines to agree?

**Approach.** Compare every eligible three-segment neighborhood in all training
records. Require the exact three spellings to occur only once in each complete
line, matching line metadata and eligible boundaries in both witnesses. Keep
all missing, conflicting or ineligible comparisons. Do not repair spellings or
gaps. Analyze the stricter interior view separately from line-edge sensitivity.

**Findings.** The interior view has 4,940 reciprocal pairs covering 1,438 literal
center spellings. The edge-permitting view has 6,430 pairs and 1,720 spellings.
Of the interior pairs, 3,264 lack original strict whole-line agreement; 1,676
also have it. This supplies additional local evidence while preserving every
old result. Not all literal local text is corroborated: nonmatching and
ineligible-neighbor cases remain visible in the complete tables.

**Significance.** We can use the stronger local evidence to test structural
assumptions without discarding a clear segment solely because a distant part
of its line has an uncertain reading. This improves the evidence supporting
future tests, but it does not turn a spelling into a meaning.

**Limitations.** Both transcriptions describe the same manuscript and may share
errors; their agreement is not independent physical validation. The method
requires exact triples and can miss real agreements. Repeated or unqualified
windows cannot establish alignment. Recorded periods are still transcriber
judgments, and line-edge permission remains an explicit sensitivity choice.

**Next step.** Use the frozen, generically selected evidence in a separately
registered structural test. Preserve the original full-corpus exclusions and
keep newly scoped model questions distinct. No semantic anchor is established.

## Complete comparison scope

All 5,464 source-locus records were visited. All 32,483 eligible directed
centers are retained, including both variants and witnesses. Pairs are counted
once through ZL, with reverse IT records checked exactly. The two variants
overlap and must not be added as independent observations.

|Descriptor|Canonical pairs|Center literal types|Loci|Folio groups|
|---|---:|---:|---:|---:|
|CONSERVATIVE_P0P1_EDGE_SENSITIVITY|6430|1720|1430|44|
|CONSERVATIVE_P0P1_LOCAL|4940|1438|1318|43|

The edge variant has 4,101 pairs without original strict whole-line agreement
and 2,329 with it. Some exact neighborhoods appear at different segment indices
because surrounding tokenization differs. The saved offset distribution keeps
these differences; the method never greedily shifts or approximates words.
No native duplicate/metadata-mismatch status happened under these fixed masks,
but all such behaviors are covered by fixtures and preserved by the method.

## All corroborated proper whole-word repetitions

This is the complete generic inventory, not selected exception rescue.

|Descriptor|Literal spelling|Maximal repetition exponent|Locus|
|---|---|---:|---|
|CONSERVATIVE_P0P1_EDGE_SENSITIVITY|alal|2|f58v.17|
|CONSERVATIVE_P0P1_EDGE_SENSITIVITY|dydy|2|f39r.6|
|CONSERVATIVE_P0P1_EDGE_SENSITIVITY|dydydy|3|f43r.10|
|CONSERVATIVE_P0P1_EDGE_SENSITIVITY|olol|2|f80v.25|
|CONSERVATIVE_P0P1_LOCAL|dydy|2|f39r.6|
|CONSERVATIVE_P0P1_LOCAL|olol|2|f80v.25|

In particular dydydy at f43r.10 is corroborated in the edge sensitivity only.
Its own source-period boundaries are literal, but a neighboring segment reaches
a locus edge; requiring all three segments to be interior excludes the window.
Do not promote it to the primary view. The uncertain dy,dy,dy case elsewhere
has not been joined. No plant name, language, physical glyph value or decoding
rule follows from these repetitions.

## Qualification and verification

Fourteen fixtures and all 14,400 ordered pairs of binary sequences of lengths
3 through6 agree with independent exhaustive literal enumeration. These checks
cover missing/metadata cases, self/other/both duplicates, ineligible windows,
index shifts and protected-source rejection. Output freezes precede audits.

Native audit imports no matching producer: it enumerates literal triples and
checks every decision, raw interval and boundary kind of every claimed match,
all source pointers/memberships, exact reciprocal indices and whole-word roots.
Formatting and count-table helpers are shared and disclosed; matching decisions
are independently recomputed. P1/P2/P3 pass. Four monitored CPU stages finish
in seconds without physical disk events. No new source, protected features,
images, dictionaries, model fitting, GPU/Azure resources or publication.

[Protocol](../experiments/E670_RECIPROCAL_LOCAL_NEIGHBORHOOD_PROTOCOL.md),
complete tables,
type/reference inventory,
audit.
