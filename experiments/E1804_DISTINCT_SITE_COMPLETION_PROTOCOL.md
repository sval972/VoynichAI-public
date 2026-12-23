# E1804 — Do open edit paths complete in the known stock?

## Source and cohort

Follow the [decision packet](20261108_POST_E1803_DECISION_PACKET.md).
The exact E008 derived TRAIN digest is reconciled manually
with E008, E1588, E1784 and E1797–1803. The bounded lookup
returns UNKNOWN_IN_INDEX_COVERAGE. There is one new pass
per phase, and earlier scopes remain closed. No raw
transcriptions, images, protected data, external source or
earlier experiment result payload. There is no native retry.
E1795 is outside design. Use E1802's aligned three-line
contexts, held physical folds and two unit maps. Stock and
word marginals come only from the other physical folds.

## Conditional observable

An eligible center and its two leaves have equal sign
length. Each leaf substitutes at exactly one position in
the center and the positions differ. The fourth form is
the center with both substitutions applied. A success
means that this exact form exists in the common other-fold
stock in the same units. This uses no fourth occurrence on
the target page. Preserve the two witness marginal fits.

For each supplied cell compute joint eligibility and
completion masses under IID and under the fixed E1777
link with the third word independent. Let p be the cell
marginal and Q the symmetric linked joint law. For a
center a and unordered leaves b,c, their two masses before
summing over all eligible paths are

- IID gives 2 p(a) p(b) p(c).
- A link gives 2 [Q(a,b)p(c) + Q(a,c)p(b)] / 3.

The leaf-to-leaf link contributes zero because the leaves
differ at two sites. An exact link also contributes zero.
A one-site static state cannot generate eligible paths.
The static one-site mixture therefore gives the IID
conditional fraction within each cell. Use the same p as
the original edit-link kernel, with its frozen quantization.

Let c be the actual E1799 maximum triple matching exposure
for the cell. A dynamic mixture can have exact and edit
exposures x and y, with x+y at most c. Exact links consume
exposure without contributing any eligible mass. The
conditional ratio is a weighted average of the IID and edit
fractions, with the relative edit coefficient bounded by
c/(1-c) when c is below one. The endpoints are the IID
fraction and the ratio at x=0, y=c. If c is one and the edit
component has eligible mass, use the pure edit endpoint.
If the edit component has no eligible mass, use IID alone
for all mixtures with a defined conditional event. This
is a generous interval for the existing fixed link, without
requiring its earlier held pair fit to be adequate.

## Decision and safeguards

Compare observed and expected completion within cells.
Weight each cell by observed eligible count within its
physical group, then weight physical groups equally. The
observed eligibility weights are supplied to all rivals.
The bounds concern these conditional summaries and are
not sampling confidence intervals or predictions of how
often an eligible path occurs.

Require at least 20 contributing groups, 200 eligible
paths and 25 outcomes on each side of completion per panel.
An observed eligible cell with zero IID eligibility renders
the comparison unassessable. Keep the direction and status
of both rival comparisons. Report an excess or deficit
only if the observed fraction exceeds the relevant endpoint
by strictly more than .02 in all four full panels and all
single-group deletions. Distinct robust obstructions can
be present for either rival. Otherwise retain both as open
for this joint criterion. Floor lower endpoints and ceil
upper endpoints on a 10^-9 grid before group aggregation
to avoid overclaiming due to rounding.

Check alternative classification and counts, exact normalized
component enumeration, zero-eligibility limits, bound
geometry and both complete invented phases. Target under
three minutes per phase and under 16 MiB of output, hard
180 seconds and 512 MiB, with fold checkpointing. Independent
audit uses a separate enumeration of observed line pairs
and alternate conditional mass arithmetic. A robust excess
would favor testing a two-site production rule but cannot
identify it from stock membership. Shared vocabulary and
sampling are possible explanations. No meaning is inferred.
