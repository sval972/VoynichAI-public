# E1914 - Does the preceding unspaced line help identify complete words?

## Decision

E1912 improves complete partition forecasts by varying the
spacing rule across lines, while recurrence and novelty miss
joint calibration. E1913 shows the predictive advantage
weakens under mixed whole-line readings. Park further share
and uncertainty variants. An explicit alternative is that
nearby lines share more complete word forms than their signs
at potential word ends could explain. If this transfers to
the unspaced task, word identities inferred from the preceding
line should help predict a new line beyond a cache preserving
the same word lengths and first and last signs. E180's cache
received the actual earlier words. E1901's global whole-word
addition lost on complete partitions. E1108 and E1268 tested
local sign or opening effects across conservative links.

## Exact scope and known information

Use one producer and one auditor pass on exact eligible E008
derived TRAIN and the two exact E1108 ZL/IT EVA link ledgers.
The history lookups report UNKNOWN. Reconcile their hashes,
roles and conservative links against E008, E1108, E1134,
E1268 and E1900/E1901/E1908/E1912–13. The ledger supplies
the recorded same-page adjacency and prior paragraph refusal.
The two full strict locus sets and all admitted links must
reconcile to the audited records, including 226 ZL and 1,213
IT eligible links. Retain all admitted links and never bridge
an absent line or outside group. No original-source retrieval,
human contact, images, raw or protected data. Exact earlier
passes remain closed. No retry or backfill.

Fit the same E1912 components on the original other folds.
Use the fixed nested weight in each fold from its committed
numerical closure. BASE is the E1912 line-wise partition
mixture. Infer expected occurrences of complete words from
the previous line's BASE posterior over its continuous
characters. Neither its actual word count nor its cuts are
passed to the cache. Use the same model alphabet including
its original unknown symbol. Retain the original literal
types for recurrence and novelty measurement. Each held
current line supplies only its unspaced glyphs to all models,
with the same three-word minimum. Both alternatives receive
the same recorded preceding line.

HISTORY substitutes a cache version of the SPELL factor in
BASE. At each width use [cache count of the word plus 20
times SPELL probability] divided by [cache width count
plus 20], using E180's fixed scale. SHAPE uses the same mass
in every width and first/last-sign cell as HISTORY. It
redistributes the mass within a cell in proportion to
actual whole-word frequencies from the off-fold fit. A
cell with no fitting word retains the original expected
cache distribution in both models. Each current partition
is normalized over all candidate cuts. The same BEFORE
component and mixture weight are retained. There is no
parameter fitting for the cache strength.

## Frozen evaluation and limits

Require 150 links in 25 physical groups in each witness.
Also require at least .20 mean redistributed fraction in
each witness. The fraction is half the L1 difference of
the cache masses divided by their total, averaged equally by
group. Report all groups and the gated support. Primary
HISTORY improvement requires .025 bits per recorded word
against BASE and SHAPE at the point and every single-group
deletion, with a positive interval in both views. Average
line scores within groups and give groups equal weight.
Resample 2,000 groups with the fixed seeds starting at
1914000 and 1914100.

For recurrence, compare expected and observed exact word
matches across the adjacent recorded lines. The models make
conditional predictions given the observed unspaced pair.
The cache is a deterministic function of the predecessor's
unspaced letters, so the expected products use the previous
BASE and current model distributions. Also report current
word count and unfamiliar forms under the unchanged off-fold
vocabulary definition. Compare these three rates with E1908's
margins, using every deletion and the full group interval.
These are specific adjacent-link comparisons. A joint
outcome requires the score and all three rate criteria.
SCORE_ONLY keeps the score pass if the joint rate gate misses.
IDENTITY_ONLY records a score advantage over SHAPE only.
Otherwise report OPEN or UNASSESSABLE as appropriate.

Qualify conservative identity routing, exact mass transfer
within width and endpoints, unchanged empty-cache spelling,
and exact mixture and pair arithmetic. Run both full-size
invented phases. Expected under four minutes and 4 MiB per
phase, hard stop at 300 seconds or 512 MiB. Preserve every
fold checkpoint and original failure. This is conditional
evidence about recorded lines. The labels do not establish
historical word order, physical boundaries or meaning.
