# E2024 — Historical abbreviation expansion leaves the opening-word score change open

## In plain language

Can expanding documented abbreviations make the rest of a
word more useful for identifying the first word in a line?
We used two readings of the same known writing. In each
original line we paired the first word with interior words
that matched its length in both readings. The word order,
line positions and paired candidates stayed the same.

The scoring rule performed worse than an even guess in
both spellings, whether it saw the first two signs or the
rest. The measured expansion effect for the first two
signs was small enough to meet the equivalence rule. The
effect on the rest was also small on average, with enough
uncertainty to leave it open. This limits the use of this
historical control for interpreting the unresolved Voynich
remainder scores. The next study will compare explicit
ways of generating related spellings using the same word
probabilities.

## Frozen comparison

The paired historical archive confirms 59,158 accepted
records, 4,068 excluded and 21,275 marked changes. Among
3,929 original line events, 1,689 contain four or more
accepted records and no exclusions. The other 2,240
have excluded records. Of the complete lines, 480 starts
are short in at least one form and 358 have no paired
interior width match. The final 851 lines in 122 page
events provide 1,696 comparisons. Among these, 324
lines in 106 page events change spelling for at least
one candidate. All frozen support gates pass.

| Held region | Abbreviated gain | Expanded gain | Expanded minus abbreviated |
|---|---:|---:|---:|
| Leading two codepoints | −.47786 [−.59416,−.37167] | −.47666 [−.58757,−.37182] | +.00120 [+.00028,+.00250] |
| Remaining codepoints | −.38286 [−.47506,−.29771] | −.39064 [−.48938,−.30190] | −.00778 [−.02496,+.00680] |

Numbers are bits per comparison against equal assignment.
Average comparisons within line, lines within an archived
page and pages equally. Intervals resample original page
events 2,000 times on fixed other-page-fold fits. All
deletions of the primary change lie between −.01149 and
−.00285. Its interval crosses zero and extends beyond the
−.02 bit equivalence margin. Primary **OPEN**, companion
prefix **EQUIVALENT**. The absolute scores are negative
under all frozen directional checks, an important limit
of the held role model on this cohort. Six lines have
no available width-matched training frame.

The change includes refitting the held law to the
documented expanded readings. This is one historical
edition and one matching design. The equivalence result
concerns the measured prefix score. In particular, the
result leaves both the presence of historical role
information and the size of a Voynich expansion effect
unresolved.

## Verification

Both source-bounded phases give identical compressed
outputs at
`530e9d6c38a128d86ecaaad271f0170dc4331237860ac5e37d402cc4a09f3e67`.
The extra verification used result files only to reconstruct
support, probabilities, page effects, deletions and verdict.
Producer 3.54 s, auditor 3.96 s with maximum working set
255 MiB. Both exact E013 passes close at freeze
`68c3571784f2228193d73d2c00bbfe1af5575139`.

[Protocol](../experiments/E2024_HISTORICAL_ONSET_REMAINDER_PROTOCOL.md) |
Closure
