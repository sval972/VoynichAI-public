# E2040 — Shared replacement pairs usually keep the same literal extent

## In plain language

The two ways of counting written units can disagree about whether
a pair of Voynich words shows a local replacement. We compared
their exact positions whenever both agreed on the relation.
The intervals usually coincide. Every shared difference uses a
wider canonical interval that includes the typed one. Some
pairs appear only under one way of counting, so the shared
interval result applies to a selected subset. Next test whether
the excess of replacement pairs requires a change inside a word
or can be confined to its edges.

## Frozen evidence

The original full counts and 30,633/220,169 opportunities
reconcile. Shared occurrences are joined within their original
page parity by the same literal words and line roles.

| Comparison | ZL | IT |
|---|---:|---:|
| Typed-only replacement | 158 | 1,097 |
| Canonical-only replacement | 502 | 3,079 |
| Shared with exact literal intervals | 437 | 3,087 |
| Shared with canonical intervals enclosing typed intervals | 104 | 528 |
| Other projected disagreements | 0 | 0 |
| Physical groups with shared events | 25 | 39 |

Among shared events, the equal-group exact interval fraction
is **88.80% [82.74%,94.56%]** and **86.90% [82.39%,91.00%]**.
Every one-group deletion stays above .86. The exact
pooled counts are 437/541 and 3,087/3,615. Earlier/later
line order is fixed, while the identity of the short form
reverses between the word maps on 9 and 27 of the shared
events. Those reversals are all contained among the broader
canonical intervals.

The frozen conclusion is **EXACT_MAJORITY** in both witnesses.
Among pairs seen in at least one map, exact shared extents
account for 437/1,201 and 3,087/7,791 pooled events. This
division reflects unknown same-pair eligibility under either
coding. Codepoint intervals belong to the archived input;
the same manuscript and related transcriptions supply them.
The comparison does not adjudicate a physical sign or show
that the two words are expansions of one observed occurrence.

## Audit and scope

Both complete results agree at
`0c744e942ceb2335f4010f58e46c9054044146e15cafacaad0540c4184427dc9`. Freeze
`3a9d3e829c57851df07d93a22d413339b8e28641`. Verified E008
identity and contiguous conversion intervals, then independently
projected both sites and joined the same actual role pairs.
Output-only checks reconstruct all counts, supports and group
summaries. Producer 12.74 s and auditor 226.07 s, both below
126 MiB. Two exact strict TRAIN passes consumed and closed.
No raw, protected or external material entered.

[Protocol](../experiments/E2040_REPLACEMENT_SPAN_AGREEMENT_PROTOCOL.md) |
Closure
