# E1948 - Learned grammar odds improve prediction and leave the rate gaps open

## In plain language

The model received the word pieces actually used on each page
and had to put them together. One version gave extra weight to
spellings that use the source's listed characters and allowable
lengths. Another gave extra weight to spellings that the full
grammar accepts. Both learned the strength of that preference
from other groups. They had no answer about whether the recorded
pairing on the page met the grammar.

The full rules helped much more than the character list. They
also beat the more detailed word-piece model in three of the
four prescribed comparisons. The remaining comparison favors
the rules in the point estimate and falls short of the practical
score margin. The new model still produced too many unfamiliar
spellings and too few exact repeats for the joint rate test.

## Frozen readouts

| Witness and fixed side | Grammar over alphabet, bits per slot | Grammar over BOTH, bits per slot | Exact repeat deficit | Unfamiliar excess |
|---|---:|---:|---:|---:|
| ZL heads | +.0727 | +.0445 | .594 | 51.719 |
| ZL tails | +.0797 | +.0438 | 1.252 | 48.735 |
| IT heads | +.0715 | +.0271 | 1.015 | 52.545 |
| IT tails | +.0758 | +.0171 | 1.223 | 52.901 |

Each primary point and all deletion means exceed +.02 and
each lower 95% fixed group endpoint is above zero. The alphabet
tilt is practically equivalent to JOIN in all panels. It changes
relative candidate weights in 104, zero, 123 and 23 slots in
the order above, versus 4,078, 3,837, 11,755 and 11,390 for
the full grammar. This unequal opportunity reflects the
candidate inventory at matched fitting budget. Fitted grammar
multipliers span about 7.2 to 20.9 across the physical folds.
The same parameter is learned independently in each panel.

Exact deficits are per thousand all-width cross-line pairs
within a literal page. Unfamiliar excess is per thousand word
slots, with unfamiliar defined by other-fold absence.
The exact comparison misses its ±1 criterion in all panels
and the unfamiliar excess remains above ±20 throughout.
Near-repetition is within its diagnostic rule in both
tails-fixed panels. Frozen result LEARNED_GRAMMAR_ODDS_SCORE_ONLY.

## Verification and limits

Native freeze 52b921dae349b59985f21ea0dc9657ea82d3843f.
All 366 literal panel-pages preserve the E1946 exact stocks,
denominators, observed counts and both unchanged model scores.
Both borrowed anchors reproduce all 13,908 generated
cohort-page entries. The new producer and auditor archives
are byte-identical after independent exact ticket and
separate root calculation paths. The phases took 114.14 and 138.17 seconds below 195 MiB.
The two E008 TRAIN and two fixed compiled DFA passes are closed. No original external
grammar body, raw text, images or protected data were accessed.

The candidate choices still require the observed page pieces,
widths and word positions. The prior grammar is explicitly
manuscript-informed. The result establishes a conditional
advantage of the full combination rules under a matched
one-parameter comparison. Historical orthography, physical
signs, language and meanings remain unresolved. This does
not meet the certified intermediate-breakthrough standard.

Next test whether the fixed signs on either side of an actual
word gap improve pairing in the stronger grammar reference,
against a control that receives the same page signs with their
adjacencies exchanged at matched word roles and widths.
[Protocol](../experiments/E1948_GRAMMAR_ODDS_PAIRING_PROTOCOL.md) |
Closure.
