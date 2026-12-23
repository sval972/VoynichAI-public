# E1602 — Historical abbreviation brings distinct spellings one edit apart

## Plain-language account

We examined an edition that records the same words in abbreviated and
expanded form. We counted pairs of written words that differ by a single
edit but cease to be one edit apart once the marked abbreviations are
expanded. We kept the words in their original positions.

Of 2,005 newly created one-edit pairs, 1,739 connect different expanded
spellings that were at least two edits apart. The other 266 connect the
same expanded spelling written in two different ways. Giving each page
equal weight, about 86% were in the distinct-spelling class. Among the
157 newly created adjacent pairs, 156 connected different expansions.
That adjacent comparison is descriptive.

This is a concrete example of a writing convention making different words
look more closely related, with the text and order held fixed. The effect
is measured in the selected edition, using its Unicode spelling and
editorial annotations. It does not identify any abbreviation in Voynich.
The next question is whether Voynich's one-edit relationships survive
where its two transcriptions genuinely differ at aligned word positions.

## Frozen evidence

`NEW_NEAR_PAIRS_MAINLY_DISTINCT_EXPANSIONS`, `AUDIT_PASS`, freeze
`8303170bb55c7dd6d4c76c2394578c3c8539092f`. All 59,158 accepted word
positions and 4,068 original exclusions retained. There are 11,347
conservative runs on 123 page events, giving 233,963 unordered within-run
pairs and 47,811 adjacent pairs. Original marked and unchanged counts
are 21,275 and 37,883.

| Pair positions | Same expanded spelling | Distinct expanded spellings | Equal-page same fraction [95% range] |
|---|---:|---:|---:|
| All | 266 | 1,739 | .14319 [.11547, .17134] |
| Adjacent | 1 | 156 | .00794 [0, .02381] |
| Separated | 265 | 1,583 | .15257 [.12375, .18501] |

The primary cohort of 2,005 pairs spans 120 page events and passes the
frozen gate of 100 pairs in 15 pages. Its upper group endpoint is below
.5. Page intervals are descriptive for this one edition. Runs can be
shorter than actual lines. Same expanded spelling is a recorded equality,
with no claim that it establishes a lexical identity or meaning.

Producer and auditor agree on all exact records and counts. The largest
resampling difference is 5.551e-17. Runtime 3.888 and 4.007 s, peak working
set below 245 MB. Four exact new derived historical passes are closed.
The old E1581 repeat incidence and placement failure remains closed.
No external source, raw edition, native manuscript or protected data
was opened. No certified intermediate breakthrough.
