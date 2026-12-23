# E1339 — Is the adjacent-repeat shortfall specific to the manuscript?

4 November 2026. Cycle 53 block 4. Prospective historical control.

E1334 found an adjacent-repeat deficit after giving a local Voynich
model exact lengths and the visible prefix. E1338 showed that a small
reuse rule improves full spelling prediction in known writing, but
that gain does not establish whether an adjacent-repeat deficit also
occurs there. Compare observed and predicted exact repeats using one
baseline architecture and comparable opportunities. A clear shortfall
in both corpora constrains the specificity of this statistic. A larger
Voynich shortfall would characterize this particular comparison only.
E1206 used different Voynich laws and count conditions. E1292/E1293
compared earlier-page variants. Defer additional reuse rates and new
historical sources.

## Frozen test

Use the exact E1338 aligned historical runs, admitted TRAIN lines and
matched native locations. Rebuild E1338's same off-fold baseline in
all four readings. Omit the first recorded word from each run or
line and keep the original boundaries. For each adjacent visible
pair, predict exact equality before observing the second spelling.
Unequal lengths force zero and remain in the opportunity ledger.
At equal lengths the baseline probability is the probability of the
preceding word given the preceding last sign and required length.
Score observed equality separately from the probability. Reproduce
the E1334 native pair, same-length and exact-repeat totals.

Standardize equal-length cases over common cells by exact length
and expected probability (below .001, .001–.01, .01–.1 or at least .1).
Each cell needs five cases in every reading. Require six cells,
150 matched cases and ten groups or pages in every reading. Otherwise
stop before effect estimation. Use fixed inverse cell counts so each
common cell has equal weight per reading. Report unmatched and
unstandardized counts. The outcome is observed minus predicted repeats
per matched opportunity, not a score of a reuse model.

Use 2,000 physical-group draws with shared draw indices across the two
readings of each corpus, with seeds 1339000 for Voynich and 1339001 for
Wormianus. Use linear central 95% intervals and renormalize fixed weights
per draw. Primary support for a shared shortfall requires all four means
above .01 and positive lower bounds. If both Voynich means pass and both
historical ranges lie within ±.01, report equivalence to zero in this
control. Otherwise unresolved. Also report the difference of the two
corpus means, each formed by equally averaging its two readings. A
larger estimate does not establish specificity beyond this corpus or
spelling architecture.

## Exposure and execution

Four SHA histories were unknown within index coverage. Reconcile via
E013, E1165, E1265 and E1338. Each phase reads both E1165 TRAIN frames
and the E013 alignment and conservative-run archives once. No raw,
protected, original annotation, image, external access, or nested
verification. Qualify exact equality forecasts and paired aggregation.
Local CPU, expected under two minutes per phase, 300-second and 32 MiB
caps. Preserve original failures and retire unused passes. Save
aggregate numeric and support records only.
