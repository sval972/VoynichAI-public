# E1490 — No robust layer-order deficit after word lengths are supplied

5 November 2026, cycle 83 block 4. **UNRESOLVED, AUDIT_PASS.**
Freeze 69e8faa9b54cd90540a18d6d288367ece50c4531 preceded native access.

## Plain-language explanation

**Question.** Does the current spelling model miss the tendency for certain
symbol classes to form one nested peak within a word, even when it is told
the length of every word?

**Approach.** Fit the established short-memory laws on other training groups.
Generate length-matched words using either independent profiles per word or
one shared profile per line tail. Test two declared treatments of e. Count
unclear words in the direction least favorable to declaring a discrepancy.

**Finding.** Neither model shows a robust excess or deficit of definite
ordering violations. With paired e, the shared-profile model averages 1.71%
definite violations in ZL versus an observed uncertainty interval of
1.38%–1.52%. IT gives 1.83% versus 1.47%–2.34%. These differences do not meet
the frozen one-percentage-point plus complete-envelope rule. The alternative
e mapping also fails that rule.

**Why it matters.** The published ordering description does not, by itself,
demonstrate a missing hierarchy in these length-matched short-memory laws.
This result does not justify adding a grammar solely to repair this statistic.

**Limitations.** The full joint outcome remains UNRESOLVED: the uncertainty
bounds themselves are not inside every generated envelope. Generated words
have more unclassified units, so their upper bounds are wider and higher.
We must not report model acceptance or that both observed bounds fit.
Lengths are supplied, training material is adaptively reused, and the two
transcriptions are related. No physical alphabet, language, meaning, historical
mechanism or certified intermediate breakthrough follows.

**Next step.** Park strengthening this partial ordering constraint. Select a
materially different mechanism only after checking completed work; retain the
profile benchmark and its earlier recurrence/variant failures. The missing
source grammar remains a separate specification limitation, not a requirement
to keep reading sources or a grammar rejection.

## Primary numbers

Percentages are equal physical-group means, not pooled token percentages.
Bounds count every unknown word as either compatible or a violation.

| View / mapping | Observed lower–upper % | PROFILE mean lower–upper % | PROFILE lower-bound cohort range % | Flag |
| --- | ---: | ---: | ---: | --- |
| ZL / PAIR_E | 1.3797–1.5219 | 1.7091–4.8943 | 1.1770–2.4907 | NONE |
| IT / PAIR_E | 1.4691–2.3362 | 1.8285–4.0892 | 1.4859–2.2984 | NONE |
| ZL / IGNORE_E | 1.2890–1.4312 | 1.4467–4.6319 | 0.8573–2.1699 | NONE |
| IT / IGNORE_E | 1.3610–2.2281 | 1.5075–3.7682 | 1.2835–1.9818 | NONE |

IID's four flags are also NONE. None of the eight law/mapping/view comparisons
places both observed endpoints within its corresponding generated envelopes.
This is not equivalence, a probability of a grammar, or an independent discovery
of the prior-art condition. Complete bounds, group counts and all 156 cohort
hashes are retained in the result archive and report summary.

PAIR_E has 103 definite violations / 7 unknown / 5,000 ZL words and
229 / 91 / 12,676 IT words. IGNORE_E has 95 / 7 / 5,000 and 209 / 91 / 12,676.
Every original tail word remains in its denominator. Opportunity counts
are 1,694/4,022 with PAIR_E and 1,350/3,183 with IGNORE_E, across 42/45 groups.
No favorable subgroup, unknown-unit repair or threshold change was used.

## Correctness, scope and resources

The source-free checks enumerate all 9,841 rank strings through length eight,
compare independent lexers and valley definitions, and enumerate tiny exact
conditional word probabilities. Native forward/backward length masses agree
within 6.24e−16 relative; maximum conditional-row sum error is 6.66e−16.

The auditor independently reconstructed fits, length conditioning, parsing,
cohorts and group bounds. The inherited general comparator permits looser
tolerances; an additional owned-result comparison enforced this protocol's
1e−10 requirement before accepting the audit. All 974 floating values agree
within 4.45e−16; integer records, cases, component choices and hashes agree.
This extra check reread only newly owned outputs, never native sources.

Producer 77.86 seconds, auditor 81.65 seconds, local CPU. Each uncompressed
archive is about 8.75 MB. Six new derived TRAIN passes consumed and closed;
no protected, raw, image, external-body or old native phase access. All previous
source failures, uncertain physical cases and closed scopes remain unchanged.
