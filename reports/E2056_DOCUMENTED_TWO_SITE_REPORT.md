# E2056 — A strict separated-change screen misses some genuine dual changes

## Plain-language summary

We checked the two-change spelling test against actual annotations
in the historical edition. There are 80 cases with two separate
annotated replacements of one recorded unit by two. The strict
screen detects 43 and locates both positions in every detection.
In the other 37, a single short contiguous rewrite could produce
the same two spellings, so the screen declines to classify them as
separated. This shows how a real two-change pattern can escape the
manuscript test. The next cycle will test a different property:
whether the words outside a neighboring pair help predict its order.

## Frozen census and assessment

The source reconciliation covers 59,158 accepted and 4,068 excluded
word records. The changed set contains all 21,275 changed words
and 21,615 aligned spans. Original records, offsets and literal
page and line events stay distinct. On 120 pages, 2,227 changed
records expand by exactly two codepoints.

| Annotated case | Additions only | At most one removed | Narrow rewrite | Separated criterion | Other |
|---|---:|---:|---:|---:|---:|
| Two exact separated spans | 0 | 0 | 37 | 43 | 0 |
| Two exact touching spans | 0 | 0 | 0 | 0 | 0 |
| Single narrow span | 0 | 2,142 | 0 | 0 | 0 |
| Single broad span | 0 | 0 | 0 | 0 | 0 |
| Other annotated pattern | 0 | 0 | 1 | 0 | 4 |

The 80 genuine dual records cover 46 original page events and pass
both gates. Their exact documented site pair is feasible before the
strict veto in all 80. After both vetoes, 43 pass and each has a
unique site pair. Raw detection is 53.75%. The equal-page estimate
is 60.14% with central 95% range [48.19%, 72.61%]. Every one-page
deletion gives [59.26%, 61.48%]. The fully located measure has the
same point, with its own registered resample range [47.61%, 72.25%].
Against the 50% reference the detection estimate is +10.14 points.
The interval crosses 50%, yielding **OPEN** under the frozen rule.

Every missed dual case falls under the narrow-span alternative.
That refusal is appropriate for excluding explanations of what
two spellings can imply. It also means the resulting category
leaves out documented two-change occurrences. This is direct
calibration for the current strict observable, not an estimate
of a Voynich abbreviation rate. No broad single-annotation
example occurs at this width in the source, which limits
assessment of whether broad single annotations can mimic
multiple physical marks. The same-occurrence historical labels
differ from the separate written words used in E2055.

## Verification and disposition

Both new historical passes complete and close with a byte-identical
audit, SHA256 `7044aa517151decab045e531f09c2371f88ee5ae181166633d42436b5aa21818` under
`f14bb2afb4f18be0403b7797987e6e4a59fbec59`. Producer 1.43 s, auditor 1.66 s,
both below 234 MiB. Output-only verification reconstructs all table
counts, exact candidate locations, gates, range and receipts.
No raw, protected, image or external material or native Voynich
words entered. This one reused edition supplies recorded codepoint
coordinates. No physical glyph count, decipherment or independent
intermediate-breakthrough standard is met.

[Protocol](../experiments/E2056_DOCUMENTED_TWO_SITE_PROTOCOL.md) |
Closure
