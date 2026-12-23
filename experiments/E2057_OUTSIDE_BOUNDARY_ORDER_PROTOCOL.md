# E2057 — Matched within-line order with and without both outside joins

## Exact source and conditional observation

One new producer and one auditor each on strict E008 derived TRAIN,
SHA256 b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
Literal history checked before registration, UNKNOWN_IN_INDEX_COVERAGE.
Manually reconcile E008 plus E1108, E1153, E1268, E1440–41,
E1509, E1572, E1607–08 and E1788. No prior outcome payloads,
raw transcriptions, images, other sources or protected access.

Preserve all 682/1,575 strict lines and 5,682/14,251 words and
each source's original positions, measurements and physical
groups. In each contiguous four-word window of one original line,
admit its two intervening words when their original typed and
canonical lengths match jointly and their literal q-onset/y-ending
flags also match. Similar spelling is neither required nor excluded.
Both original words are body positions. Both exterior words and
four original indices remain supplied for both candidate orders.
Each identical-word pair has one arrangement and is counted
but omitted from the binary score. All other qualifying pairs
have exactly two orders. Scoring overlapping windows within
a line gives a composite of proper per-window forecasts.
Both witnesses and maps stay separate.

## Fitted references and hypotheses

Outside each held physical fold, learn body word inventories by
joint widths and literal q/y flags. Use the eighth-of-line bin of
each original token index. The POSITION weight for a word in a
bin is its exact cell count plus 16 times the out-of-fold add-one
width/flags word prior with one unseen category. For the two
admissible words of the same lexical cell, probability denominators
at each position cancel. Each arrangement weight is the product
of the two position weights. Its observed-order probability is
its own weight divided by the sum of the two weights.

For all original consecutive within-line tokens outside the
held fold, estimate the probability association of the recorded
last and first units. In each map use a pooled add-one joint table
over boundary units and one unseen category. In each cell of
both adjacent roles, exact joint widths and q/y flags, smooth its
joint table by 16 counts from the pooled table. Obtain both
marginals from the smoothed joint law. Define the positive edge
factor as its joint probability divided by the product of its
two marginal probabilities.

For INNER multiply POSITION by the factor between the two
intervening words. For FULL multiply INNER by the factors at
both outside joins too. Normalize all three separately over
the same two orders. Roles, widths, q/y flags and supplied
context are fixed under the two assignments. There is no
in-sample test fit or new E1509 table tuning. These are three
finite comparative models. An inner-only preference predicts
the exterior factors will not systematically improve proper
score beyond that preference. A continuing effect can
change the odds as well as flip an inner preference.
A successful model need not reproduce an entire line.

## Decision

Require 100 distinct matched tests in at least 20 physical
groups for every contrast and 50 responsive tests in at least
15 groups. A responsive test has exactly different proper
probabilities under the two compared models. Use exact rational
forecasts and exact tie and flip classifications. Record INNER
versus POSITION as a diagnostic along with cases where the
strict preference reverses under FULL. Compute held log2 gains
in bits per qualifying pair with equal weighting within
physical group and across groups. Use the existing 2,000 draws,
seed 2057000 plus +100 for IT, +10 for canonical, and offsets
0–2 for FULL–INNER, FULL–POSITION, INNER–POSITION. Use margin
.01 bits, signed central 95% range and all one-group deletions.
Positive joint outcome needs FULL to beat both other laws in
both maps and witnesses. All other supported combinations remain
OPEN, including practical equivalence at the contrast level.
Preserve support failures and no weaker selected subgroup.

Verify the complement identity for reversed candidates, all
normalizers, empty-cell handling and known synthetic exterior
information. Producer uses exact arrangement weights and
out-of-fold enumeration. Auditor independently makes a held-fold
subtraction and orientation odds product. Keep calibrated score
precision through a fixed outward 10^12 grid at the group level.
Both actual-like invented paths and existing checks precede
access. Use local CPU, expected under one minute each, with a
240-second time cap, 768 MiB peak, 8 MiB result and 1 MiB
physical-group checkpoint ledger. Preserve original failures,
retire unused passes and use only new output after execution.
No retry or adjustment of data, model or gate.
