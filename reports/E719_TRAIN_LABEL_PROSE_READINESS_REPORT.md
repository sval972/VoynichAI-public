# E719 — A conservative label/prose comparison has one-folio support

16 October 2026. TRAIN source/readiness inventory only. No word recurrence,
meaning, physical plant identity or language has been measured here.

## Plain-language explanation

**Question.** Can we compare a short plant label with the surrounding prose
without first guessing what either means?

**Approach.** Read only training-page blocks from the two existing transcriptions.
Keep every uncertain record, but identify a conservative candidate set where
both transcriptions give the same complete single-token herb label and agree
on at least one prose line on that page. Use the existing source role tags.

**Finding.** Seventeen labels meet those particular conditions, all on the
two faces of folio88. That is a possible local comparison, with limited breadth.
It cannot support a general claim about all plant names in the manuscript.

**Limits.** A source tag saying “herb label” is an attribution, not a verified
picture/name connection. The two transcriptions may share mistakes. Many other
labels fail these conservative rules; that does not make them meaningless.
We have not yet counted whether any selected label reappears in the prose.

**Next step.** Register an exact-word recurrence census on this fixed set.
Keep same-page, opposite-face and other-training-page occurrences separate;
report missing support and avoid interpreting recurrence as a translation.

## Source scope and complete denominators

The [protocol](../experiments/E719_TRAIN_LABEL_PROSE_READINESS_PROTOCOL.md)
selects unchanged ZL/IT page blocks by the existing TRAIN split before passing
their bodies to the existing IVTFF parser. Metadata headers alone identify
protected blocks, whose text is not parsed or summarized. No protected text
enters the new source ledger. Source versions and split assignments are unchanged.

There are 5,464 retained TRAIN source rows: 2,817 ZL and 2,647 IT. The union
has 2,817 locus identifiers, 2,647 shared and 170 missing an IT witness. No
role-type mismatch occurs at shared loci. This does not mean their text agrees.

| Source | Nominal label rows | Plain label rows | P0/P1 prose rows | Plain prose rows |
|---|---:|---:|---:|---:|
| ZL | 643 | 382 | 1,862 | 699 |
| IT | 497 | 480 | 1,861 | 1,603 |

“Plain” is an operational source policy, not handwriting certification. It
requires supported alphabets/locators, no parser uncertainty flags, nonempty
strict tokens and certain boundaries. Label comments must have the documented
clock-shaped syntax; prose comments can be paragraph markers or well-formed
text tags. Their physical positions remain unverified. Every failure reason,
raw source span, boundary, linked locator and complete string remains retained.

All nominal L types were inventoried, including container, star, zodiac and
unclassified roles. Plant-fragment Lf has 100 shared rows: 28 paired plain-equal,
27 single-token. No Lp row is shared. The final candidate rule requires Lf/Lp,
paired plain-equal single-token text and at least one paired plain-equal P0/P1
line on the same page. Exactly 17 rows on f88r/f88v meet it. Container labels
were not silently reinterpreted as plant names, and multiword labels were not
split to increase the candidate pool.

The [complete inventory](../results/E719/v1/summary.json) retains all role
and page counts. A narrow recurrence study may be descriptive on this one
physical group; no statistical support minimum or broad generalization gate
has been invented after seeing its size. Existing failed H008 designs remain
failed and closed. This is a different role-support question.

## Verification and interpretation

Nineteen correctness fixtures cover protected-block poison text, source
coordinates, comments, uncertainty, invalidity, role/witness mismatches,
multiword boundaries, linked locators, candidate selection and immutability.
The [independent audit](../results/E719/v1/independent_audit.json) uses a
separate header-first scanner and readiness/count implementation. It rebuilds
all source rows and coordinates, all pair predicates, every page/role count
and every candidate. It uses the unchanged previously qualified IVTFF parser;
it does not certify the parser's historical interpretations or physical roles.

The original source annotations and witness strings remain separate. Literal
concordance is useful evidence about a record's stability, not two independent
readings of a known semantic word. One sheet's two faces are not independent
manuscript samples. Eligibility does not make a drawing's species known or
establish that a nominal label names the neighboring drawing.

Production/audit guards report no physical disk events. There was no new
source acquisition, image view, OCR, recurrence/substring/semantic measurement,
native model fit, protected-page parse, GPU, Azure, installation, reset,
external contact or publication. This readiness scope is complete and closed.
