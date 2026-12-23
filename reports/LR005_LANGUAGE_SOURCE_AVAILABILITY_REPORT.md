# LR005 — Source-data recheck keeps the Hebrew reproduction gate open

2026-10-04. Documentary source-availability review. No translated corpus, Voynich text, image or new language score acquired or evaluated.

## What changed and what remains missing

The original author repository still resolves to the exact2016commit already preserved in L001. Its visible history supplies code and documentation, not the experimental input files. Later UDHR project repositories provide version-pinnable source leads, but this review cannot identify the original380-language cohort or reproduce its exact preprocessing and splits. The Hebrew claim therefore remains a hypothesis whose original input gate is unresolved. Existing E060/E061 results, including strong closed-set rankings and every failed acceptance gate, remain unchanged.

Unicode's current project page states that it stopped hosting UDHR in Unicode in January2024. That changes where a future replacement collection would come from; it does not invalidate the original paper's reported historical source. [Unicode project notice](https://www.unicode.org/udhr/).

## Author release and visible history

The author release is still pinned at e86ef47f79fef9a68438260436050a37e29d4c45, committed2016-02-10. Its README attributes omitted experimental data to licensing and space and specifies the expected training/test file formats. We preserved the current API and version-pinned README responses with timestamps and hashes. [Author repository](https://github.com/bmhauer/hk-langid/tree/e86ef47f79fef9a68438260436050a37e29d4c45).

Seven visible commit records were inspected. Six recursive-tree requests succeed without truncation; the remaining request returns404. Its commit metadata names the canonical empty Git tree, independently identified by hashing the standard empty-object bytes. That inference is recorded separately from a successful HTTP tree response; the404body is preserved. The head has16 files. Across visible history there are17 distinct file paths because an earlier README.md was renamed to README. None is a dataset directory or a .tra/.dev/.tes/.lm experimental input. This establishes absence in the inspected release/history, not nonexistence elsewhere or impossibility of reconstruction.

## Replacement-source leads, not the original benchmark

| Maintainer repository | Pinned current commit | Commit date | Translation XML file paths | Commits returned by before-release query |
|---|---|---|---:|---:|
| eric-muller/udhr | 588b3f4b2d0467aff54842a4b926551b69d5a66a | 2026-07-28 | 533 | 0 |
| behnam/unicode-udhr | 547ac2beee10e1804055b63811f15034432ae559 | 2020-03-02 | 461 | 0 |

The first repository describes itself as the UDHR in XML project and points to its maintainer's website. The second describes itself as UDHR in Unicode. Both repository metadata records begin in2017, and the bounded API queries return no commit before the original code release. These snapshots are later candidates, not a recovered2016release. The counts refer to XML file paths, not independently verified languages or complete texts: alternate scripts, versions and incompleteness still need qualification. No XML translation files were opened or downloaded. [UDHR in XML repository](https://github.com/eric-muller/udhr/tree/588b3f4b2d0467aff54842a4b926551b69d5a66a), [UDHR in Unicode repository](https://github.com/behnam/unicode-udhr/tree/547ac2beee10e1804055b63811f15034432ae559).

The maintainer website timed out through the browsing tool; we did not treat that as evidence of permanent unavailability. Raw API results and repository documentation are sufficient for the bounded leads above. We did not inspect forks, contact authors, claim all possible archives were exhausted or infer corpus permissions from the code license.

## Implications for the research plan

1. **Exact reproduction remains gated.** It still requires original language/source identifiers, corpus version, filtering/tokenization, splits, and the selected35-symbol Currier input used in the paper. A later replacement must be named explicitly and cannot be reported as an exact reproduction.
2. **A replacement must answer a new question.** Adding languages or changing sources alone cannot justify rescuing the failed E061 distance threshold. A useful registered question could assess sensitivity to candidate coverage on independently assigned replacement controls, preserving absent-language tests and word-length diagnostics. No replacement metric or run is registered here.
3. **Keep meaning separate from nearest-language ranking.** Our four-language control has positive rankings but overlapping genuine and absent-language distances. That is a practical limit on acceptance, not evidence that Hebrew is false or that a replacement collection will necessarily fail.
4. **Qualify sources before reading new text.** A future acquisition needs source-version and rights records, explicit cohort and role assignments, raw hashes, transformation rules, duplicate/translation dependence handling and an exposure log. Neither candidate grants access to the project's closed historical or native evaluation sets.

Reader engineering continues in E191 on the existing FIT images. The language-study source gate is a parallel lane; these documentary findings do not require interrupting that fixed training experiment.

## Verification and preserved failure

All21 raw HTTP responses are hashed and checked:20successes and one preserved404. Both candidate trees are explicitly nontruncated. No native or translation text files were acquired. The first source-inventory checker incorrectly expected the head's16 paths to equal the history-wide union; it failed because the earlier README.md adds a17th path. Its code/failure record are retained, and a separate version2 checker uses the documented union count. No source response changed. Metadata verification supports the bounded inventory, not linguistic accuracy, licensing conclusions or benchmark equivalence.

## Plain-language explanation

**Question.** Can we obtain the actual language examples used by the study that suggested Hebrew?

**Approach.** We checked the researchers' published code and its visible history, then looked for versioned copies of the multilingual collection they cited. We kept this to source information; we did not run a new language guess.

**Findings.** The researchers' code is available, but its experimental data is still missing from that release. There are useful later collections we could investigate. They are not yet shown to be the same collection used in2016.

**Limits.** A missing dataset in one repository does not mean it cannot be recovered elsewhere. Later collections might provide useful controls, but using them would be a replacement study with its own limits.

**Next step.** Define a specific question and qualify a version-pinned replacement before downloading its text. Retain tests that let the classifier say none of its candidate languages fits; do not interpret the closest choice as a translation.

[Scope](../literature/notes/LR005_source_availability_scope.md), response manifest, historical query manifest, verified inventory, [original review](../literature/notes/L001_hauer_kondrak_review.md), [positive rankings and acceptance failure](E061_ORIGINAL_METRIC_CONTROL_REPORT.md).
