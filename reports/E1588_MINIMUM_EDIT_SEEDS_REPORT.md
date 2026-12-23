_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1588 · How many independent forms does a one-edit copier need?

## In plain language

Suppose each new form is either an independent introduction or a one-sign
change to a word already available. Can a single independent introduction
per group of pages account for the recorded words? We gave that rule a large
donor stock. It could use every recorded word from every other eligible TRAIN
group, either strict recording, either of two ways to count signs, and any
order for the words within the group it was trying to produce.

Eleven groups still have at least two separate word families that the rule
cannot connect to the supplied stock or to each other. For the primary
count, each family had to contain a spelling at the same position on an
entire retained line where both recordings agree. Each such family needs
an independently introduced form under the specified rule. The audit
reproduced the result exactly.

The result identifies a limit on a particular copying rule. An unrecorded
word between two families, a larger edit, or combining words could change
which families connect. The two recordings also share a manuscript and can
share reading errors. Next measure how sensitive the constraint is to a
bounded allowance for unrecorded bridge forms. The result supplies no reading
or meaning.

## Frozen result

`ONE_SEED_BUDGET_OBSTRUCTED`, exact `AUDIT_PASS`. Freeze
`43b138770b2e5078fb2b55a15c8f38037c54838a`. Each graph allows either one
literal or one canonical edit. The optimistic graph additionally allows
donors and edges from either recording. Externally supplied stock for a
group comprises all eligible recorded forms from the other TRAIN groups.

| Graph | Types | Distinct edges | Components | Group-exclusive components | With corroborated word | Groups with two or more corroborated components |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL | 1,923 | 7,448 | 252 | 240 | 85 | 14 |
| IT | 3,744 | 17,085 | 448 | 433 | 55 | 11 |
| Optimistic donor union | 3,900 | 17,489 | 501 | 485 | 52 | 11 |

The last row is primary. It exceeds the frozen eight-group breadth rule.
Twenty-three of 45 groups have at least one corroborated exclusive component.
The maximum lower bound from corroborated components is seven in one group.
The unrestricted observed minimum uses every exclusive component, including
those supported by only one reading. The primary figure uses only the
corroborated subset and therefore gives a lower bound. Group membership,
word-hash inventories and all witness-specific labeled edges are retained.

All 682 ZL and 1,575 IT strict lines supply 5,682 and 14,251 word
occurrences, including original first words. For corroboration, 441 of 679
common loci have identical complete retained tails. They supply 3,063
paired positions and 1,114 distinct literal spellings. Corroboration is
positional agreement within related recordings. The generous graph union
serves only to admit potential connections. The individual records stay
separate and no combined transcription is produced.

## Verification and limits

Production 2.337 s, audit 12.957 s, both under 131 MB working set. The two
retained results have identical SHA256
`12c00e94eb009bdf3106ba17f69ce94a8d0f8ab45c9bbef3180fbb71a7508b15`.
All four exact TRAIN passes consumed and closed. The original E008 conversion,
E1569 placement, and E1571 reading-floor results were left intact. No raw

This is a reproducible conditional mechanism constraint and new intermediate
progress. Its support depends on a strict TRAIN inventory and explicit edit
rules. Multi-edit operations, broader source stock, glyph ambiguity, skipped
lines and unrecorded bridge forms remain outside the certificate. The broad
published self-citation generator includes operations beyond this graph.
The result meets no certified intermediate-breakthrough standard and does
not identify an alphabet, language, reading, or historical production rule.
