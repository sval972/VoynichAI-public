# E661: repetition constraints depend on recorded gaps and whole-line eligibility

## Plain-language explanation

**Question.** How securely do the repeated manuscript word forms behind the
latest model exclusions agree across the two transcriptions?

**Approach.** Audit ALL21strict repeated-word occurrences, not just the difficult
ones. Retain each complete passage plus the six existing transcription/spacing
views and their original source rows, flags and exclusions. Never repair gaps
or remove a token.

**Findings.** Only four target records have identical complete strict passages
on the other side; these are the two directions of TWOphysical positions,
both olol. Thirteen targets have an ineligible strict counterpart, two have
the same token in different complete passages, one lacks the same position
and one differs at the original index.

For dydydy at f14v.6, ZLrecords dy,dy,dy with uncertain gaps while ITjoins the
three pieces. ZL's existing uncertain-JOINview exactly matches the full ITpassage;
its SPLITview separates the pieces. At f43r.10, both original source records
contain the literal separated segment dydydy, but ZL's whole-locus policies are
ineligible because of a ligature elsewhere. That is not a disagreement about
every local segment. Eeoseeos likewise has an uncertain ZLgap before its final s,
and the preexisting JOINview matches IT's full passage.

**Significance.** The exact E660model exclusions remain valid for their fixed
inputs. Their broader interpretation is limited by word boundaries and
eligibility. A missing strict token can reflect an unrelated issue elsewhere
in its line, not absence from the source or a demonstrated reading error.
We should not turn a rare-token dictionary shortage into a language rejection.

**Limitations.** Two transcriptions of the same manuscript are not independent
manuscripts, and spacing views are sensitivity conventions. We made no image
judgment about whether a physical gap is a word boundary. Retained raw source
observations above are descriptive, not a new locally repaired corpus or a
license to discard difficult tokens. Format P0is inherited prose selection,
not a meaning. No new decoding, language, plant identification or translation.

**Next step.** Close this finite context audit. Prepare fresh known-source
controls for the native-sign->plaintext-chunk direction, carrying boundary
uncertainty, unknown assignments and out-of-fitting-word predictions explicitly.
Avoid another round of fitting an outcome-chosen native subset.

## Complete strict target ledger

Index is zero-based in the original target locus. Reciprocal rows are retained
and are not independent corroborations.

|Target strict view|Locus|Index|Repeated token|Other strict status|
|---|---|---:|---|---|
|IT|strict-v1|f100v.16|3|eeoseeos|POLICY_INELIGIBLE|
|IT|strict-v1|f103v.27|1|arar|TOKEN_AGREEMENT_DIFFERENT_CONTEXT|
|IT|strict-v1|f106r.8|1|oror|POLICY_INELIGIBLE|
|IT|strict-v1|f106v.27|6|arar|POSITION_MISSING|
|IT|strict-v1|f111r.25|7|alal|POLICY_INELIGIBLE|
|IT|strict-v1|f14r.3|4|olol|FULL_LOCUS_MATCH|
|IT|strict-v1|f14v.6|4|dydydy|POLICY_INELIGIBLE|
|IT|strict-v1|f14v.7|2|dydy|POLICY_INELIGIBLE|
|IT|strict-v1|f31v.1|6|arar|POLICY_INELIGIBLE|
|IT|strict-v1|f39r.6|6|dydy|POLICY_INELIGIBLE|
|IT|strict-v1|f43r.10|9|dydydy|POLICY_INELIGIBLE|
|IT|strict-v1|f43v.13|9|amam|POLICY_INELIGIBLE|
|IT|strict-v1|f58r.39|3|olol|POLICY_INELIGIBLE|
|IT|strict-v1|f58v.17|1|alal|POLICY_INELIGIBLE|
|IT|strict-v1|f77v.17|6|olol|POLICY_INELIGIBLE|
|IT|strict-v1|f78r.24|4|olol|FULL_LOCUS_MATCH|
|IT|strict-v1|f80v.25|2|olol|POLICY_INELIGIBLE|
|ZL|strict-v1|f102v2.31|4|sheshe|DIFFERENT_TOKEN|
|ZL|strict-v1|f103v.27|1|arar|TOKEN_AGREEMENT_DIFFERENT_CONTEXT|
|ZL|strict-v1|f14r.3|4|olol|FULL_LOCUS_MATCH|
|ZL|strict-v1|f78r.24|4|olol|FULL_LOCUS_MATCH|

Nine literal repeated types are preserved in union: alal,amam,arar,dydy,dydydy,
eeoseeos,olol,oror,sheshe. All21targets occur in18locus IDs. Both source rows
exist for every selected locus(36rows), so zero missing-source slots does not
mean every derived policy is eligible.

Across126policy context slots:81full matches,25ineligible,8different tokens,
7token agreements in differing whole contexts,5missing original positions.
These counts include same-witness policy matches, repeated source references
and reciprocal targets. They are not81independent confirmations.
All source flags, raw lines, token lists, formal units/spans, paragraph markers,
boundary arrays, source hashes/line pointers and blocked-policy reasons remain.

## Critical boundary observations, without corpus changes

- f14v.6: ZLliteral segment dy,dy,dy versus ITdydydy; comma is the already
  documented uncertain-gap convention. Existing JOINgives full-locus equality,
  SPLITgives separate tokens. Neither is selected as the true reading.
- f43r.10: both raw source rows contain .dydydy.qotar at the corresponding
  end of the locus. ZLalso contains qo{ckhh}dy elsewhere, and the original
  ligature flag prevents a complete eligible locus in all policies. This
  raw-source observation is not a newly admitted strict token or shifted alignment.
- f100v.16: ZLraw eeoseeo,s versus ITeeoseeos; existing JOINfull-locus match,
  SPLITdifferent token at the original index. A single codepoint gap changes
  whether the entire string is a repeated block.
- f102v2.31: ZLsheshe versus ITshesee at the same index in eligible passages.
  Neither spelling is manually corrected. Arar atf103v.27agrees as a token but
  the complete passages differ; it gains no strict full-locus corroboration.

These are outcome-informed observations from the fully retained audit records.
No dictionary/capacity score is recomputed on any selected policy or exception.

## Verification and preservation

All12scientific fixtures pass. Independent producer-free replay checks all
21targets,126policy slots,36complete original source rows, eligibility reasons,
positions, full passage/metadata equality, count summaries and TRAINphysical
membership. Code/output freezes precede aggregation/audit. Both monitored
stages finish with no physical disk errors. All files remain in this project.
No new source parser, spelling normalization, manual image reading, protected
text, GPU/Azure, download, publication/contact, reset or closed optical extension.

[Protocol](../experiments/E661_REPEATED_WORD_CONTEXT_PROTOCOL.md),
[summary](../results/E661/v1/summary.json),
independent audit.
