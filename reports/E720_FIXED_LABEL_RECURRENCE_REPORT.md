# E720 — Exact herb-label recurrence is sparse in the fixed TRAIN subset

16 October 2026. Complete source-occurrence census, not a translation or
independent validation. Fixed candidate group is one physical folio.

## Plain-language explanation

**Question.** Do the 17 selected herb labels reappear as exactly the same
written words in the nearby prose?

**Approach.** Keep the labels fixed and look for exact whole words. Count
their own page, the other face of the same sheet and other training pages
separately. Report the conservative agreeing-line subset and each transcription
on its own. Do not trim endings or try similar-looking words after a miss.

**Finding.** None appears in its own page's fully agreeing prose subset.
Each separate transcription supplies one same-page matching label. Six of the
17 labels appear somewhere in eligible training prose in every view; the other
11 do not. Both deliberately strict recurrence criteria fail.

**Meaning for the strategy.** We cannot currently use verbatim repetition
in nearby prose as a reliable bridge from these label locations to meanings.
The result does not show that the labels are meaningless or cannot name plants.
Writing forms, inflection, selection of readable prose and source-role
uncertainty remain possible explanations.

**Limits.** These labels are all on f88r/f88v, and the same training material
has been studied before. Agreement is not independent physical truth. An exact
repeated word can have several roles; absence from this subset is not absence
from the whole manuscript.

**Next step.** Keep this census closed. A distinct physical source-role check,
selected before pixels, could assess whether a nominal label's actual writing
and drawing relation is sufficiently localized to support any future anchor.
Do not soften exact-match rules or add meaning guesses to improve this result.

## Target projections and complete denominators

The [registered protocol](../experiments/E720_FIXED_LABEL_RECURRENCE_PROTOCOL.md)
uses all unchanged E719 candidates. There are 17 label rows and 17 distinct
literal spellings, not verified words with known meanings. PAIRED_EQUAL is an
explicit concordant-locus projection retaining both witness pointers; it is
not a replacement or merged transcription. Each witness-specific view uses
its own unchanged plain P0/P1 source rows.

| Target projection | Prose loci | Token opportunities | Pages | Physical groups | Labels with any exact hit |
|---|---:|---:|---:|---:|---:|
| PAIRED_EQUAL | 438 | 3392 | 82 | 43 | 6 |
| ZL_PLAIN | 699 | 5725 | 88 | 43 | 6 |
| IT_PLAIN | 1603 | 14406 | 96 | 45 | 6 |

Regions are disjoint by recorded page/group. OTHER_FACE means other eligible
pages in the same physical group; no text is joined across lines or pages.
All exact coordinates and per-label opportunity denominators are retained.
Linked locators and overlapping views do not become independent observations.

| Target projection | Own-page hit labels / occurrences | Other-face hit labels / occurrences | Other-TRAIN hit labels / occurrences |
|---|---:|---:|---:|
| PAIRED_EQUAL | 0 / 0 | 1 / 1 | 6 / 35 |
| ZL_PLAIN | 1 / 1 | 2 / 2 | 6 / 59 |
| IT_PLAIN | 1 / 1 | 2 / 2 | 6 / 108 |

The same six label identities have any eligible prose hit in all three views.
All 209 label-to-target hit records retain target locus, page/group, token
index and original source-row pointer(s). Counts across views reuse text and
must not be pooled as independent support.

## All fixed labels, without spelling repair

These are literal EVA transcription identifiers, not phonetic or semantic
readings. Columns contain matching target-token occurrences; “any” spans the
three disjoint regions. No label was omitted because it failed to recur.

| Label locus | Literal EVA | Paired own | Paired other face | Paired other TRAIN | ZL own | IT own | ZL any | IT any |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| f88r.13 | `oram` | 0 | 0 | 2 | 0 | 0 | 3 | 3 |
| f88r.14 | `dary` | 0 | 0 | 3 | 0 | 0 | 3 | 7 |
| f88r.15 | `okol` | 0 | 0 | 3 | 1 | 1 | 11 | 23 |
| f88r.16 | `sorory` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| f88r.17 | `otyda` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| f88r.25 | `ofaldo` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| f88r.3 | `orald` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| f88r.4 | `oldar` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| f88r.5 | `otoky` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| f88r.6 | `otaly` | 0 | 0 | 1 | 0 | 0 | 2 | 7 |
| f88v.13 | `cheosdy` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| f88v.14 | `okaiin` | 0 | 1 | 25 | 0 | 0 | 42 | 70 |
| f88v.2 | `cheocthy` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| f88v.28 | `otydary` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| f88v.29 | `otdordy` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| f88v.3 | `cpheor` | 0 | 0 | 1 | 0 | 0 | 1 | 1 |
| f88v.5 | `otokol` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

R1 required every selected label to recur on its own page in PAIRED_EQUAL:
FAIL, 0/17. R2 required every selected label to recur anywhere in BOTH separate
witness views: FAIL, 6/17. These reject those precise source-projection
criteria, not H013, botanical names, inflection or meaningful language generally.
They are descriptive outcomes, without p-values or population confidence.

## Audit, preservation and scope

Fourteen correctness fixtures cover exact words versus substrings, repeated
tokens, region partitions and denominators, duplicate label spellings, missing
prose, witness coverage, line boundaries, source roles/protection, invalid
duplicates and immutability. The [independent audit](../results/E720/v1/independent_audit.json)
does not import the recurrence module. Its exhaustive nested scan reconstructs
all three target selections, 51 label/view records, every opportunity denominator
and all 209 hit coordinates; all summaries and both criteria agree.

The complete records and exact source
bindings remain available. No uncertainty is silently repaired. Source-role
and historical unit assumptions remain unresolved; the audit does not certify
them or prove the interpretation of a repeated word.

Both execution guards closed without physical disk events. No new raw source,
protected text, image/OCR, spelling alternatives, dictionary/language scoring,
model training, GPU/Azure, installation, reset, contact or publication occurred.
The fixed recurrence scope is CLOSED; preserve its misses rather than add a
post-outcome substring, suffix, extra-candidate or broader-prose rescue.
