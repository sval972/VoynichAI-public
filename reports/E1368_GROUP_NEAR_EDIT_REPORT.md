# E1368 — The samples spread one-edit relatives too widely across lines

4 November 2026, cycle 59 block 3. Concentration UNDER, group pool UNRESOLVED. Independent audit passed.

## Plain-language account

Earlier samples contained fewer neighboring words that differ by one glyph edit. We asked whether this happens because the sampled word pool of an entire manuscript group has fewer related words, or because the samples put related words on different lines.

For each line, we kept its word lengths and compared two expectations. One draws words from the line itself. The other draws from the entire group. Voynich's individual lines offer more one-edit opportunities above their group pools than the samples do, in both transcriptions. The group-pool comparison remains unresolved across the two views. This makes getting related words onto the same line a distinct target for a production model.

One possible next test compares words that share a single variable glyph position with a process that makes edits at independently chosen positions. Triples of related words can distinguish the two where pair counts alone cannot.

## Frozen results

Equal-group rates per 1,000 tail adjacencies. Reference columns give medians and central 95% ranges across 39 archived cohorts.

| Quantity | ZL actual | ZL reference | IT actual | IT reference |
|---|---:|---:|---:|---:|
| Expected from group vocabulary at actual length slots | 34.423 | 31.797 [28.240, 36.346] | 35.454 | 32.394 [30.531, 34.631] |
| Line inventory minus group-pool expectation | 9.082 | 2.703 [−.297, 8.771] | 10.708 | 5.310 [2.580, 8.884] |

Both concentration estimates exceed the upper reference bounds and the preset one-per-1,000 median margin. Both support gates passed. In the group-pool diagnostic, the mean signed vocabulary components are +.834 ZL and −.623 IT, compared with length-slot components of +2.238 and +4.115 and unmatched-cell components of −.547 and −.469. This descriptive accounting suggests that the group-pool gap tracks slot lengths more consistently than the probability of one-edit relatives at a fixed pair of lengths.

## Verification and limits

The producer counted substitutions using masked spellings and counted each distinct deletion once. The auditor enumerated alternate glyphs directly and independently handled repeated letters in deletions. Both recovered the earlier line-inventory totals, verified all 2,257 original and 88,023 archived lines, and produced identical output hashes. The 786 bounded passes are closed under freeze `92efd7d9e9`. Production took 24.55 seconds and audit 38.98 seconds.

The samples receive each manuscript line's local glyph composition. The word pools and slot lengths are also supplied to the expectation calculation. The result constrains the allocation of related forms in this conditional reference. It leaves the cause, the original writing units and any language or reading unresolved, and falls below the intermediate-breakthrough standard.
