# E1136 — Supplying letter content removes this recurrence flag

31 October 2026, cycle 8 block 2. Production COMPLETE; independent replay audit
PASS. Explicitly conditional on original
unspaced glyph strings G AND line word counts K; not complete free generation.

## Plain-language account

**Question.** Earlier generators produced too few exact word matches across
lines, even when supplied with the original word counts. Does that mismatch
remain if they are also supplied with each line's original letters in order?

**Approach.** Keep those letters and counts fixed and draw only the spaces.
Use two unchanged models: a local graphic-gap rule and the stronger continuous
character model. Compare 39 complete generated cohorts per model and transcription.
Every group's letters, word counts and possible cross-line word pairs stay exact.

**Finding.** Neither model is flagged by the registered repetition check in
either transcription. The observed rates fall inside all four cohort envelopes;
the observed-minus-median differences are also below the frozen practical margin.

**Why it matters.** Providing actual letter content changes the earlier failure:
these local spacing rules can retain this amount of exact-word repetition under
the strong G/K givens. The previous generators' repetition shortfall therefore
does not establish that a richer boundary-placement rule is necessary. Their
content generation remains a justified target for investigation.

**Limitations.** This is compatibility with one statistic under supplied content,
not equivalence, model acceptance, recovered word boundaries or a repaired free
generator. Original G preserves substantial between-line information and may
encode the very recurrence of interest. Actual physical letters, transcription
spacing, group content and longer spelling dependencies remain unresolved. The
two witnesses share a manuscript and the TRAIN material has been used adaptively.
No language, sounds, meanings, historical mechanism or certified intermediate
breakthrough is established.

**Next step.** Check whether conditioning on each line's local transition counts,
rather than its entire ordered glyph stream, still preserves recurrence. This
could separate line-specific local composition from longer repeated forms.
First check prior work and uniform-sampling feasibility; no new experiment,
source access, parameter search or relaxation is authorized by this suggestion.

## Frozen results

C is equal-physical-group mean exact-word collision across different lines.
All values below are per thousand eligible word pairs. The margin compares the
observation with the median, separately from the envelope condition.

|Witness/model|Observed C|Median|39-cohort 2.5%–97.5% envelope|Flag|
|---|---:|---:|---:|---|
|ZL GAP4_CUT|7.610066|7.562455|6.729612–8.638571|NOT_FLAGGED_BY_THIS_CHECK|
|ZL CONT_CUT|7.610066|7.892342|7.227241–8.426756|NOT_FLAGGED_BY_THIS_CHECK|
|IT GAP4_CUT|7.160215|7.315314|6.844881–7.902164|NOT_FLAGGED_BY_THIS_CHECK|
|IT CONT_CUT|7.160215|7.272950|6.721214–7.717108|NOT_FLAGGED_BY_THIS_CHECK|

Both model outcomes are NO_SAME_DIRECTION_MISMATCH. These are not acceptance
labels or independent-source confidence intervals. All 39 cohorts, group cases,
secondary R values and undefined-C singleton groups remain in the results.
Primary support is 42 ZL/44 IT groups; total 43/45 groups and 682/1575 lines.

For comparison, E1132 supplied K but generated letters: observed 7.610/7.160
versus median 4.662/4.363, flagged UNDER in both witnesses. That earlier result
and all E1131 free-generation failures remain unchanged. Here neither actual
cut positions nor word lengths/templates enter the sampler. G and K explicitly do.

## Reproducibility and exact scope

Prospective protocol experiments/E1136_GLYPH_COUNT_GIVEN_RECURRENCE_PROTOCOL.md;
registration data/metadata/E1136_preregistration.json and pre-native code freeze.
Only checksum-bound E1122/E1124 derived TRAIN factors, identities, original
streams/counts, frozen model snapshots and E1126 observed collision records.
No fit, raw transcription, VAL/FINAL/provider TEST, image or network access.
E1135's VAL counts and closed source passes are not model inputs or features.

The producer samples from an exact-count binary log-potential backward table.
The auditor replays independent original-context/remaining-count recursion for
CONT and scalar polynomial recursion for GAP4, including random states, strings,
conditional densities, original-source identities and all cohort statistics.
Direct original CONT row products provide another conditional-density check.
Shared source definitions/libraries remain; this is not independent paleography.

Six source-free scientific tests passed, including exhaustive tiny-mask
normalization for every allowed count, forced/rare-event cases, independent
replay, collision fixtures and source/denominator guards. Source-free forecast
29.220s qualified below the fixed 750s gate. Native production took 122.488s
(process/log completion 130.22s), retaining 176046 lines and 780 checkpoints,
46,117,697 output bytes before final metadata. The forecast underestimated
source/output overhead; the 900s phase and 128MiB caps stayed unchanged.
Maximum producer density residual 1.404e-13 nats and transition normalization
residual 1.422e-14. Audit took 71.053s and checked all 176046 lines, 780 checkpoints,
6864 group statistics and exact conserved-denominator/glyph/count checks.
Maximum independent density residual 2.843e-14 nats, direct CONT 5.685e-14.
No censor, dropped line, redraw, restart, seed, source, model or tolerance repair.

Exact conditional model/seed/observable scope CLOSED after the completed audit;
no new contexts, margins, cohort seeds or conditional score rescue. Existing
E1123, E1129, E1133/E1134 and protected/source closures remain unchanged.
