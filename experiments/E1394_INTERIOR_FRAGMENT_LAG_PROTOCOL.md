# E1394 — Do immediate neighbors share ordered interior fragments?

Cycle 64 block 4. Freeze before the derived TRAIN frame passes.

## Decision

Select a comparison of ordered interior bigram sharing at lags one and two.
A mechanism that carries short fragments preferentially from the immediate
neighbor predicts more excess at lag one. A line-wide inventory preference
can raise both lags without this distance contrast. E022 and E1286 measure
whole-word similarity and E1173 measures exact word-pair recurrence across
lines. This test holds each word's own glyph multiset fixed. Park more cohort
count variants and any reopening of the exact E1385 adjacency comparison.

## Frozen population and expectations

Use exact E1165 literal EVA TRAIN. Drop the first word of each line and keep
every remaining consecutive triple. Score the final word as target and the
preceding two as donors. Strip one first and one last literal codepoint from
each word only for this measurement. Admit triples with both donor cores the
same length and all three cores at least two codepoints long. No bridging
over exclusions. Preserve identities and distinguish same-length and short
eligibility failures. Include repeated words and repeated bigrams by labeled
occurrence. The two donor-target pairs have identical numbers of possible
bigram-slot pairs. These are transcribed positions, not physical sign claims.

For each donor-target pair count identical ordered bigrams over the Cartesian
product of their internal bigram slots. Inventory expectation comes from
independently shuffling each core's labeled glyph occurrences. A specific
ordered fragment xy has probability c(x)(c(y)-[x=y])/(m(m-1)) in any slot of
a core of length m. Multiply the corresponding donor and target probabilities
and sum over fragments and slots. The orientation reference independently
reverses or retains each core. Its expectation is half the sum of observed
overlap and overlap with one core reversed. This keeps each core's unordered
fragment inventory. The inventory residual splits into observed minus
orientation and orientation minus inventory expectation exactly.

## Support and outcomes

Require at least 120 matched targets, 12 groups and 1,000 paired fragment-slot
opportunities per witness before estimating effects. Otherwise report support
only. Aggregate observed minus expected per 1,000 opportunities within group,
then weight groups equally. Primary is the lag-one minus lag-two difference
in inventory residuals. Use 2,000 paired group resamples, seeds 1394000/1.
NEIGHBOR_EXCESS requires both lag-one residuals and both primary differences
above five with positive lower bounds. REMOTE_EXCESS mirrors the difference
and requires positive lag-two excesses at the same margin. SMALL_LAG_GAP
requires both primary ranges within [-5,5]. Otherwise UNRESOLVED. Report
both lags and orientation components regardless of decision. The comparison
cannot assign copying or historical direction and does not remove all local
language or morphology effects.

## Verification and closure

One pass on each exact E1165 TRAIN frame per phase, four total. Producer uses
bigram multiplicities and closed-form inventory expectation. Auditor counts
slot matches directly and calculates exact expected overlap from labeled
glyph-pair inventories. Check inventory and reversal formulas against full
enumeration on invented repeated-glyph cores. Save counts, fractions, group
effects and indices without spellings. Cap each phase at 90 seconds and 4 MiB
per decoded input/output. Preserve failures and retire unused passes. No
raw, protected, external, image, generated or earlier verifier access.
