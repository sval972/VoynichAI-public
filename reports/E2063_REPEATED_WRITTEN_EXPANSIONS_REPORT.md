_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2063 — Exact written repeats can have different documented expansions

## In plain language

We used a readable medieval edition that records both written
abbreviations and their expansions. We asked whether two
instances of the same written form always expand to the same
word spelling. We required two different expansions to appear
in at least two recorded page events each before calling a
conflict repeated.

Eleven written forms met that requirement. Exact repetition
still gave the same expansion in 99.85% of our matched
cross-line pairs. This is a good clue in this edition and
can still fail in documented cases. Too few mixed-expansion
pairs were on adjacent recorded lines to measure a context
effect with the frozen design. Next test a separate prediction
in the Voynich manuscript: if two occurrences contain the same
middle word, can the preceding sign improve the held prediction
of the following sign after matching layout and word lengths?
The historical result supplies no translation of either sign.

## Exact historical evidence

| Measure | Count |
| --- | ---: |
| Accepted records / excluded records | 59,158 / 4,068 |
| Marked changed records / documented spans | 21,275 / 21,615 |
| Original page events / recorded line events | 123 / 3,929 |
| Distinct exact marked written forms | 3,860 |
| Marked forms observed across at least two page events | 1,014 |
| Marked forms with any two distinct expansion labels | 38 |
| Replicated conflicting written forms / qualifying expansion labels | 11 / 26 |
| Same-written, same-role cross-line pairs / conflicting expansions | 58,836 / 87 |
| Pages with a cross-line conflict | 16 |
| Adjacent recorded-line pairs / conflicting expansions | 4,730 / 3 |

Repeated witness evidence retains the hashes of both written
layers plus original page-event, record ID and byte coordinates.
Pairs stay within one original page and first/later role.
Common identical forms dominate pair counts, and all records
come from one edition. Written equality does not settle word
meaning. The structural exception concerns a fixed inverse from
this exact aligned visible string alone. It does not estimate
the frequency of ambiguity in another tradition.

The adjacent-line comparison requires variation in the page's
actual expansion assignments as well as repeated forms. The
seven eligible cells yielded 40 adjacent pairs from five page
events, below all three frozen thresholds. Of those, 38 agree,
which is insufficient to estimate the effect. The joint result
is MULTIPLE_EXPANSIONS/UNASSESSABLE. There is no independent
intermediate breakthrough on the Voynich manuscript.

## Audit and disposition

Freeze `924822997e2606a68e0e3010a4874acc18e8444c`. Exact AUDIT_PASS with digest
`0f0636b20a1abf8d69241976ce3b98e0830708cf76257347104ed25d51dd1f0a`. Producer 1.628 s, auditor 1.626 s, each below
246 MiB. Independent occurrence enumeration reproduces collapsed
line counts, guarded conditional expectations, identities and
the 59,158/4,068 source census. Explicitly excluded archived
line events remain in the adjacency roster. Both exact historical
source passes are consumed and closed. The edition is Karl
CC BY-SA 4.0. No native Voynich, raw, image, network or
protected source access.
[Protocol](../experiments/E2063_REPEATED_WRITTEN_EXPANSIONS_PROTOCOL.md) |
Closure
