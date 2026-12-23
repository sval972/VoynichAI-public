# What the reported material date establishes

23 December 2026 · Internal methods audit A–M · No study or historical revision

**Keep the earlier account.** The reported combined parchment range is useful evidence about material. Its endpoints alone cannot reproduce the calculation. Even perfect recalculation would leave open how long the material waited before copying and whether other parts were added later.

## Historical claims and missing links

|Question|Narrow statement supported|What would change it|
|---|---|---|
|Material|The [dating summary §1](../production_order/DATING_20261223.md) preserves the 2012 clarification, 1404–1438 labelled 95% and 1411–1430 labelled 68%. Only label and endpoint arithmetic checked. No reconstructed probability law.|Contemporary calculation record with inputs, covariance, curve release, model, interval components, rounding and program version.|
|Agreement|A combined estimate is described. Neither within-item scatter nor independence can be checked here.|A documented map from readings to independent units and an uncertainty and consistency report.|
|Contemporaneity|A common-event calculation could be precise even with undetected differences.|Evidence for one event or a justified multi-event chronology with bounds on separation.|
|Representation|The earlier account describes four pages. Coverage of the rest is unknown.|How material units were identified and selected, which were absent and which shared an origin.|
|Copying|Use of a given support follows its availability. The [dated-books comparison](../dated_books/INDEX.md) recovered no independent maximum wait.|A date directly linked to use of that stock, or defensible limits on storage and survival.|
|Additions|Dating parts of a core need not date other parts.|Independent sequence, repair and membership evidence. No bound on the last addition from a core alone.|

## M · Direct checks and dependency

|Stage|Best check in scope|Limit after removing its source family|
|---|---|---|
|Repeatability|[K, FIRI §5 and §10](AGREEMENT.md) compare duplicate differences with quoted error.|Remove FIRI and the direct within-facility dispersion finding disappears. Agreement with an assigned value cannot replace it.|
|Across facilities|[K, VIRI stage 3](AGREEMENT.md) reports differences in spread and compares with assigned references.|Remove VIRI and this specific comparison disappears. FIRI still has consensus checks. Removing SIRI and its later overview costs context only. Dropping the whole Glasgow series leaves no direct intercomparison here.|
|Combining several readings|[A, historical Oxford guidance](REPORTING.md) identifies an available procedure. No direct validation of the historical combination located.|Removing guidance loses a possible interpretation. The procedure actually used remains undocumented either way.|
|Reference chronology|[L, timescale comparisons](VALIDATION.md) check relative alignment. The underlying synchronization and its later discussion form one chain.|Removing that chain loses the alignment check. Neither alignment nor independent early anchors measures historical coverage.|
|Interval accuracy|[L, Bayliss et al., Table 5 discussion](VALIDATION.md) compares sequence endpoints against calendar dates and reports misses.|Without that comparison no direct endpoint check remains here. Remove both IntCal20 papers and the earlier synchronization still cannot test that version.|
|Final report|[A](REPORTING.md) traces the narrow historical account through the prior summary.|Omitting the clarification loses the basis here for the specific pair of labels. Independent validation literature cannot supply them. Removing the dated-book analogues changes no calculation and establishes no delay.|

No cross-round percentages, calendar success fraction or new confidence level assigned. Reported rates without both counts and exclusions carry no decision weight. [A sources](SOURCES.md) · [K–L versions, overlap, access and incident limits](BENCHMARK_SOURCES.md). [D](REFERENCE_PLAN.md) established version references only. Table reuse permission was unresolved, so numerical comparisons of published curve editions were omitted.

## Demonstrations only

* [B](BOUNDS.md) shows sharp limits conditional on two masses and delay assumptions. [C](POOLING.md) checks why failure to detect heterogeneity leaves several explanations.
* [E–G](REGIONS.md) show disconnected sets in 21 of 80 invented density calculations at 68%, and how averaging away a common reference error changes precision.
* [H–J](COVERAGE.md) distinguish average, fixed-year and simultaneous coverage. In the reverse example with uniform prior, error 2 and constant reference error, a nominal 95% shortest interval covers 96.19% on average and 86.82% at index 100. In the fictional 24-unit collection a miss leaves upper counts of 11, 12, 16 or 19 depending on the random design. None describes the book.
* [K examples](AGREEMENT.md) check how the same flag total can affect different numbers of facilities.

## Local replay

From project root, these commands check invented examples and saved arithmetic only. The final check also verifies local links and digest label structure. Source passage checksums identify the indexed extracts at access. The replay cannot authenticate a changed web page.

```powershell
python -I -B -S tools/material_ranges.py
python -I -B -S tools/material_pool.py
python -I -B -S tools/date_regions.py check
python -I -B -S tools/date_shared.py check
python -I -B -S tools/date_coverage.py check
python -I -B -S tools/date_population.py check
python -I -B -S tools/check_date_index.py
```

**Stop here.** A–M complete within source limits. The most useful missing evidence is the original statistical reporting record, followed separately by evidence tying material to use. No request issued. No work waiting on review.
