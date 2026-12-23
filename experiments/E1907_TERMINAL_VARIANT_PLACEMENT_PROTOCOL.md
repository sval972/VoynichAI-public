# E1907 - Does a reversible ending-sign rule change hidden-space recovery?

## Decision

E1905 found that spelling predicts complete recorded divisions
better than facing signs in known Latin and English prose.
The E1900 Voynich point direction is reversed. E1906 found that
the sign before a cut accounts for most of the manuscript
gain over widths, with no reliable additional benefit from
the sign after it. E199 shows that reversible terminal variants
can alter language-ranking statistics, and E004b does the same
for character entropy using a different, length-changing
operation. E263 compares specific putative equivalences for
whole-word native prediction. These do not test whether placing
new types at the ends of words moves the advantage between the
two complete-partition laws when their inventories match.

Compare two executable channels for the same known text.
The ending channel marks selected existing signs in word-final
positions. A position-neutral channel assigns the same variants
to occurrences of the same underlying signs without favoring
finals. Both channels retain the original words under a fixed
inverse and have identical unspaced sign histograms, word
widths and actual divisions. An advantage confined to the
ending channel would establish that this fixed reversible rule
can produce a stronger relative facing-sign cue than the
matched alternative. A weak or negative shift would limit this
particular rule. Defer sign insertion because it also changes
widths. Do not infer a historical glyph equivalence from a
positive control.

## Exact data and channels

Use one producer and one auditor pass per exact E087 FIT
paragraph-span ledger, retaining all E1905 data-role guards.
Both exact hash history lookups return UNKNOWN. Reconcile with
E085–93, E199, E339 and E1905–06 and preserve their closures.
The experiment uses neither protected source roles nor E008,
E013, actual manuscript glyphs, images or new external sources.
Use the published numerical E1905 result only for closure
checks of the shared roster, group inventory and fit hashes.
No old fit extractor, backfill or retry.

Reuse E1905's eligible disjoint seven-word windows, five
whole-group folds, 22 selected FIT groups and 256 fitting
windows per fold. Use the same targets and fit identities.
Select the five most frequent codepoints in each source's
fitting windows, with ties in codepoint order, as in the E199
TOP5 principle. FINAL replaces each selected codepoint at a
true word ending with its unique single-codepoint counterpart.
MATCHED assigns the exact number of those replacements for
each base sign within each window to its lowest hashed
occurrence identities. The hash uses the namespace, locus,
base sign and occurrence coordinates. Terminal occurrences
remain eligible in MATCHED. No hash search. Inverse mapping
and exact width and histogram agreement hold separately for
every fitting and query window. Keep immovable cases.

Train the same WIDTH, EDGE, SPELL and AUG partition laws
separately on each resulting surface. They receive a continuous
string and the usual common three-word minimum. True divisions,
variant identity or location labels, and the true count of
seven are unavailable to the scorer. E087's original editorial
word boundaries are used to construct the challenge and check
answers.

## Evidence rule

Primary contrast per source is (EDGE minus SPELL) in FINAL
minus (EDGE minus SPELL) in MATCHED, in bits per recorded
word. Average the differences over equal source groups.
Require both source panels to meet E1905's cohort rule and
at least 200 held variants per source with at least 30% at
nonterminal positions under MATCHED. Use all single-group
deletions and fixed 2,000 group resamples, seeds 1907000 and
1907100 plus fixed contrast offsets. Require a point and
every deletion above .025 bits with a positive interval.

- REVERSES requires the primary gain in both, EDGE over SPELL
  in FINAL and SPELL over EDGE in MATCHED under the same rules.
- ADDS records a primary gain in both with any reversal screen
  missed. WEAKENS requires both primary contrasts to meet the
  symmetric negative rule.
- Other supported results are OPEN. Inadequate support is
  UNASSESSABLE with no rescue selection.

Report exact partition recovery separately, including both
models relative to WIDTH. The comparison concerns only model
sensitivity to one constructed channel. It leaves the native
mechanism, representation differences and meaning unresolved.
The width-only results must agree across both channels
and reproduce the matching E1905 reference by group.

Qualify the inverse and per-window histogram on movable and
immovable cases, reuse the exact partition oracle, and require
complete audit of both programmed phases on full-size invented
inputs. Expected under three minutes and 4 MiB of results per
pass. Hard limits 300 seconds and 512 MiB with fold checkpoints
and original failures preserved.
