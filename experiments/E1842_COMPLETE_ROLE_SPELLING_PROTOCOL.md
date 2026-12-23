# E1842 — Do line roles change endings alone or complete spellings?

## Bounded decision

1. Select a complete conditional spelling comparison. E1839 and E1840 exclude majority production from their observed donor stocks, while E1841's within-line retained-sign test lacks support. An exchangeable latent stem remains possible. A role-sensitive suffix law leaves the generated prefix invariant by role at a fixed width. A distributed role spelling law lets the prefix change too. This study scores every sign of held words under both laws and a shared baseline. E1172 predicts a selected internal sign, E1474–76 test stopping, E1837 supplies the page's words and E1752 tests dependent reuse given a separate word law. None compares the specified complete distributions on unfamiliar finals with a common suffix law.
2. Park a relaxed one-position exact-matching study. Use the wider cohort to assess both predictive performance and joint generated patterns.
3. Defer fresh intake. Known SHA history UNKNOWN within coverage, manually reconciled with E008, E1752 and E1839–41. One new E008 derived TRAIN pass per phase. No raw, protected, images, outside sources or native retries.

## Complete laws and information supplied

Use every strict noninitial occurrence, keeping witnesses and unit maps separate. Give all models its active word width, SECOND/INTERIOR/LAST role and original slot geometry. Train on other physical folds. Each alphabet consists of all signs from the eligible fitting noninitial words and one unseen bucket. Map held signs absent from fitting to that bucket and report affected counts. For STA1 generation, probabilities describe the observed-unit strings at the supplied STA1 width. No inverse transcription or enforcement of the alternate width is assumed.

For active width L and position j counted from zero, shared probabilities use nested categorical estimates. Start from uniform on the fitting alphabet plus the unseen bucket. Add a total of one uniform prior count to all sign counts. Shrink counts at (L,j) toward this law using eight prior observations. Then add the last observed sign and the last two observed signs, shrinking each new context toward the previous estimate with eight prior observations. Contexts with fewer past signs simply use the available context. With no counts, the distribution backs off exactly. For the role-specific distribution shrink the matching role counts at (L,j) and the available last two signs toward the final shared distribution with sixteen prior observations.

- SHARED uses the shared distribution at every position.
- SUFFIX uses the role-specific distribution for the last two positions and shared distribution elsewhere.
- DISTRIBUTED uses the same role-specific distribution everywhere.

Every law predicts a complete active-unit string at known length. SUFFIX and DISTRIBUTED use identical suffix conditionals; their word-score difference is entirely due to earlier positions. The held comparison uses original literal EVA novelty outside the fold, including first words as a novelty veto only. First words never fit a law. All words and all finals are also reported. No target page identity, word, suffix, sign, paired width, novelty status or earlier text from that page enters a forecast.

## Decision and adequacy

Require in each view 25 groups and 200 novel final words. Primary is DISTRIBUTED versus SUFFIX on novel finals. A preferred law must beat the other and SHARED by .025 bits per whole word in full and every physical-group deletion and have a positive lower endpoint on the ordered contrast with 2,000 draws. Use equal-group means. The preferred law must also have full all-word score no more than .025 below either rival. Both witnesses and maps must qualify in the same direction. Freeze separate seeds by contrast and panel. Score ties or all misses remain unresolved.

For each law simulate 19 complete held layouts with independent words at the supplied roles and active widths, using common seeds. Report group-balanced final novelty in the active map, cross-line exact equality between final and nonfinal roles on a page, and within-line adjacent distance exactly one. The calibration novelty stock consists of all fitting words that can be represented without the unseen bucket. A string containing that bucket is counted outside the stock. Equality and edit calibration use the same projected signs in generated and observed strings. A diagnostic passes if the observed rate is inside the simulated range and median is within .05 novelty, .003 exact and .005 edit. All three must pass in all views for joint adequacy. Retain the scoring decision separately if generation misses. Role-dependent word marginals do not themselves generate cross-word dependence. Neither a score nor a match identifies an underlying language or meaning.

Qualify complete normalization by enumeration on a small alphabet, construct cases favoring each law, verify independent score and calibration arithmetic, and run both full-size invented phases before native. Keep only fold, word-score aggregate and generated cohort fingerprints to avoid large native ledgers. CPU expected under two minutes per phase after qualification. Hard 300 seconds, 512 MiB and 16 MiB output. Checkpoint each fitted fold and each simulated replicate. Preserve partials and retire remaining passes after failure.
