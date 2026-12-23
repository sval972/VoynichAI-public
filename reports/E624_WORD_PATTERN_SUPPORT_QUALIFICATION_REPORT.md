# E624: reusable word-pattern alignment tables

## Plain-language explanation

**Question.** Can we stop rediscovering the same possible letter alignments
without changing which writing rules are allowed?

**Approach.** Words such as “aba” and “xyx” share a repetition pattern.
We solve each pair of word/observation patterns once, then rename the units
and symbols back literally. Each observation gets a table of every permitted
partial rule. A later search must find one rule compatible with all tables.

**Finding.** All8,696 small models and5,000 larger artificial cases pass.
An independent checker verifies272,652 literal word/raw pairs and1,499,520
full-key comparisons. There are2,444 distinct canonical pattern pairs and
206,046 cache hits. Twenty-seven fixtures pass. No table is truncated.

**Limits.** This qualifies an exact optimization, not a new decipherment.
We have not yet shown that it solves the hard controls or manuscript cases.
Missing units in a row remain unrestricted; they are not assigned a default.

**Next.** Run a separately registered blind known-control pilot. Only then
decide whether to apply these tables to the remaining native union models.

## Scope and exactness

Every local unit occurs in the word equation, so its code must be a substring
of the observed raw sequence. Local pattern enumeration therefore needs no
other atoms. Original global capacity is checked separately and never replaced
by the smaller local alphabet. A row remains an injective partial key, with
every literal raw-index/word-index support preserved. Ordinary completion
capacity does not imply formal unique decodability or identify a language.

All13,696 cases complete, including833 original-domain capacity failures.
The independent auditor imports neither the compiler nor E615. It enumerates
all length1/2 cuts for canonical and literal equations and all120/1,320 full
keys in the two small modes. Larger inventories up to37 and alphabets3/59/242
are checked through exact local cuts, never full large-key enumeration.
The scientific fixtures separately exercise L1, repeated units, literal
renaming, duplicate provenance, empty groups, bounds and resource censors.

Producer body 5.603516s; audit body 18.224584s, descriptive
CPU timings, not a native speedup benchmark. All terminal storage guards are
clean. Row, pair, cache and time limits preserve incomplete status; a partial
table cannot justify a negative shared-key decision.

No native search, protected-text/image exposure, vocabulary or code-bound
change, GPU, Azure, publication or contact occurs. No novel general table
algorithm, physical glyph identity, word meaning or decipherment is claimed.

Sources: [protocol](../experiments/E624_WORD_PATTERN_TABLE_PROTOCOL.md),
audit,
[summary](../results/E624/v1/summary.json).
