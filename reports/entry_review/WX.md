_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# W–X | A corrected transcript can hide shared mistakes

22 December 2026 · Synthetic planning only. **No reviewed external release qualified for a complete comparison.** A volunteer archive comes closest to preserving the initial observations. A high-quality consensus file alone cannot show whether the original readings were independent. No material acquired, no change to [E2446](../E2446_LETTER_SITE_DECISION.md).

## W · What the paired challenge found

[Locked design](W_plan.md) 7139b528ac · [generator](../../tools/entry_challenge.py) · 40 collection receipts · completion hash · all 60 summary rows · [audit](../../tools/entry_summary.py). Each column below is a mean over the same 40 paired collections. One collection contains 384 two-choice lines on 12 sheets. Error and hidden rates divide by all 768 choices. The hidden share is the mean of the collection-specific fractions of final errors left in unreviewed agreements. The ± values are standard errors across collections, in percentage points. These are consequences of invented probabilities.

### Review can improve accuracy while missing most of the remaining mistakes

Literal spacing and a reviewer who sees only disputed choices, without seeing A's answer.

|Original process|A wrong %|A and B disagree %|Final wrong %|Hidden wrong %|Hidden share %|Unsafe independence calls / 40|
|---|---:|---:|---:|---:|---:|---:|
|Fixed independent errors|10.28|18.16|1.94 ± .07|1.06|53.96|15|
|Common line difficulty|10.13|16.42|2.62 ± .11|1.88|70.84|1|
|Opposite preferences|10.19|18.91|1.62 ± .05|.66|40.50|19|
|Linked letter and space errors within A|10.32|18.19|1.91 ± .08|1.06|54.35|0|
|B sometimes takes A's answer|10.28|9.16|6.09 ± .13|5.65|92.63|32|

In every one of these five conditions all 40 collections ended with fewer errors than A while retaining at least one unreviewed joint mistake. Inheritance gives more apparent agreement and worse final accuracy than the fixed model. In the fixed model, literal spacing, blind resolution of every choice yielded 4.78 ± .11% error. Reviewing disputes plus a random quarter of agreements yielded 2.58 ± .08% with 29.06% of final mistakes hidden. Giving the reviewer A's answer under those two sampling rules yielded 7.60 ± .14% and 6.49 ± .13%. Under dispute-only review with access it was 6.17 ± .13%. Random audits help reveal shared errors. Replacing accurate agreements with noisy new answers can increase total errors.

As an analytic check, with independent error .10, disagreement probability is .18 and a shared error has probability .01. For a blind reviewer making .05 errors and auditing fraction a of agreements, final error probability is .05(.18+.82a)+.01(1−a). It is .019, .02675 or .05 for a=0, .25 or 1. Under half inheritance the .09 dispute probability and .055 shared error give .0595 at a=0. Blanketing B's spaces as absent instead of retaining them raises the measured fixed-model dispute rate to 34.33% and dispute-only final error to 4.70%. The expectation for disputes is (.18+.50)/2. With a literal-space truth that discrepancy reflects the artificial policy as well as reading mistakes.

### Two associations can come apart

The deliberately unsafe observer calls the entries independent whenever the absolute covariance of the **two observed disagreement indicators** is at most .005. The relevant hidden comparison instead concerns the two people's errors **on the same choice**. In the inheritance case the two choices are generated separately. Observed cross-choice covariance averages −.00116, close to zero, although true cross-person letter error covariance is .0467 (population .045). This explains the 32/40 false calls. For common difficulty the corresponding values are .01916 and .00883. Erasing B's spaces raises false calls in that model from 1/40 to 21/40. In contrast, linking errors within A yields true covariance .06509 between A's two errors and .00071 across people on the letter, with zero calls. No test of cross-person independence is validated by this construction. Opposition of preferences can itself produce marginal dependence because the two people react to the same truth.

The CSV reports proportions, means, standard errors and defined counts with suffixes 00, 01, 10 and 11 for every joint table. A and B give error indicators in letter, space order. rawD and shownD compare initial and recorded discrepancies. final gives post-resolution errors. peopleL and peopleS cross the two people on each choice. The receipt records sheet losses in order A, B, displayed B, disputes, reviewed, final mistakes, hidden mistakes. Each data row is a collection, with sheet and line indices fixed by construction. The tiny implementation recomputed answers rather than error indicators and agreed on 51 fixtures in every cell. The audit checked every collection, shared variants, sheet sums, disputed-choice identities and seeds. No real disagreement rate is estimated.

## X · What external evidence would be enough?

[Source decisions and links](RST.md) · release ledger · [identification limits](UV.md) · [planning arithmetic](../../tools/entry_coverage.py).

1. **Closest for disagreement.** [Shakespeare’s World](https://doi.org/10.5334/johd.237) describes retained individual contributions and placement information. The smallest additional evidence is a licensed, de-identified crosswalk of independently submitted full literal lines tied to the same version and stable pre-entry line boundaries, with raw whitespace, abbreviation policy, revisions and an attestation of distinct contributors and prior assistance. Fragments selected by volunteers do not establish complete overlap. No need to expose personal IDs.
2. **Closest for reconciliation procedure.** [New Testament methods](https://doi.org/10.1163/9789004399297_009) describe double entry and discrepancy work. Need both linked premerge streams, their coverage and the dated resolution, including which inputs were visible. A blind or calibrated reference on a probability sample of agreements as well as disputes would be needed to estimate shared mistakes. No adjudicator assumed perfect.
3. **Geometry or workflow only.** [READ](https://zenodo.org/records/835489) distinguishes corrected baselines from unreviewed polygons. [Bentham](https://zenodo.org/records/44519) provides a line-level format lead. The [DTA rules](https://deutschestextarchiv.github.io/dtabf/transkription.html) and [By the People workflow](https://blogs.loc.gov/thesignal/2023/05/btp-retirements/) help specify correction and release histories. They cannot replace missing first passes.

Without common paired originals, the full-line agreement table, discordance by location and the rate of original co-errors are unidentified. Even perfect paired originals do not reveal which agreement was wrong. Without review selection and truth evidence, selective correction and independent re-entry may produce the same final file. A shared unidentified normalization step or repeated contributors across sheets can defeat any nominal sample size.

**Illustrative conditional capacity, no proposed test or admission.** If fixed comparable binary decisions were available from independent units, two [V](UV.md) histories imply initial agreement .82 versus .84. For 3,000 independent comparisons the first upper-tail cutoff of size at most .05 under .82 is 2,495 agreements, with exact size .04964 and power .89735 under .84. This distinguishes two specified rates only. The same agreement statistic cannot separate the three .82 histories for any sample size. The calculation uses exact binomial integer sums checked against enumeration for tiny samples.


## Reproducible checkpoint

Read-only commands from root. The first convenience loop passed the letters of the verify option as separate PowerShell arguments and stopped at argument parsing. With the option passed as one string all eight checks passed. No measurement, census or held simulation may be repeated.

```
python -I -B -S tools/letter_run.py verify
python -I -B -S tools/letter_verify.py verify
python -I -B -S tools/letter_book_audit.py
python -I -B -S tools/entry_schema.py
python -I -B -S tools/entry_identification.py
python -I -B -S tools/entry_challenge.py test
python -I -B -S tools/entry_summary.py check
python -I -B -S tools/entry_coverage.py
```

