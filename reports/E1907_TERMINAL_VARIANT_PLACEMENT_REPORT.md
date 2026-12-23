# E1907 - Reversible ending variants help facing signs while spelling still wins

## In plain language

Voynich's strongest cue for a recorded space is the sign just
before it. Could a reversible change to letters at the ends of
words create the same advantage in known prose? We changed
selected ending letters in Latin and English. A matched control
used exactly the same variant counts, placing them throughout
the same words and passages. The original letters are exactly
recoverable in both cases. Ending placement helped the
facing-sign model relative to spelling. Spelling still assigned
higher probability to the recorded divisions in both sources.
This narrows what the tested ending rule can explain. Next
check whether the manuscript models recover repeated words
without being given the actual number of words per line.

## Frozen evidence

**TERMINAL_VARIANT_ADDS**, freeze
`1fa6e485933e59c1d177a5821ff3933aa8529456`. The original
E1905 windows, group folds and 1,792-word budgets agree
exactly. Every channel uses the same signs per window, the
same widths and the same underlying words. There are 264
held windows in 22 source groups per panel. In the matched
placement 457 of 828 Latin and 313 of 622 English variants
land away from the word ending, clearing the 30% support gate.
The fitting letter sets are a/e/i/t/u for Latin and a/e/i/o/t
for English in all folds.

| Source | EDGE–SPELL with ending placement | EDGE–SPELL with matched placement | Shift with ending placement |
|---|---:|---:|---:|
| Latin | -.23497 [-.38849, -.09720] | -.35098 [-.50875, -.19221] | +.11601 [.02806, .19730] |
| English | -.83498 [-.96229, -.70148] | -1.14860 [-1.28678, -1.01148] | +.31361 [.24522, .37810] |

Scores are bits per recorded word. Worst single-group shifts
are +.10062 and +.29923. Both pass the primary screen.
Ending placement increases exact recovery for both laws.
EDGE rises from 0.00% to 4.92% in Latin and from 2.65% to
10.98% in English. SPELL rises from 11.74% to 26.14% and
from 48.48% to 63.26%. The score reversal screen misses in
both sources. These are artificial encoding changes in known
prose. The result leaves the effect of other encoding rules
and the historical identity of Voynich signs unresolved.
It falls below the intermediate-breakthrough standard.

## Verification and closure

AUDIT_PASS, maximum difference 2.66e-15. Verified all source
journals, result hashes, fit hashes and held-group identities.
Both width-only ledgers match E1905 exactly. The original
invented data fell below the movement gate, and their audited
records are retained alongside the qualified fixture. Producer
42.0 seconds and auditor 71.6, below 97 MiB. Four exact E087
FIT passes closed. No actual manuscript, original-source or
protected access.
[Protocol](../experiments/E1907_TERMINAL_VARIANT_PLACEMENT_PROTOCOL.md) |
Closure
