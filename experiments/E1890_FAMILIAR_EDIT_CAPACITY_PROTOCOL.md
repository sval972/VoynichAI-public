# E1890 - Capacity of a centered link between familiar words

## Question

Can the centered one-edit link used by E1887 and E1888 reach the familiar-only
rate of E1889 once it receives the correct familiarity labels? Use bound
calculations to distinguish three cases. An allowed strength could reach the
rate, the centered link is too limited but a wider coupling can reach it,
or the fixed spelling law rules out every coupling tested by the bound.

## Exact scope and cohort

Use only the E008 derived archive with SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The bounded history index returns UNKNOWN. E008's conversion report and
the E1886–89 reports and closures establish identity and extensive adaptive
TRAIN reuse. Register one new producer and one new auditor pass, with no
retry. E1889 records provide a checksum and aggregate reconciliation at
closure. Prior experiments' passes stay closed. No protected data, image,
raw, historical or outside input.

Match E1889's strict noninitial adjacent EVA slots, widths, physical
groups, folds and literal outside-fold familiarity. Analyze edges with
both labels familiar. Use separate readings and both E1889 fitted laws,
MIX and BASE, conditional on width and exact membership in the representable
outside-fold word stock. Widths, layout and familiarity are supplied.
Unlike E1888, the link can act on all supplied familiar endpoints,
including words whose outside-fold occurrence was only at a line opening.
Demand 20 physical groups, 200 focal edges and literal-label agreement per
witness. Require E1889 geometry, familiar counts and observed rates to match
at closure. Width gaps larger than one have zero one-edit capacity.

## Test

For independent slot probabilities p and q, let r(x) and c(y) be the total
probability of one-edit partners and let m be the unlinked edit rate. For
each pair, multiply p(x) q(y) by

    1 + t [I(edit) - r(x) - c(y) + m].

The addition sums to zero along each row and column. The mean edit rate
is affine in t. Report its value at t = .95 / (max r + max c - m),
the E1888 scale and largest registered strength, and at the largest
nonnegative legal t, using 1 / max(r+c-m) over nonedit pairs. The latter
ceiling grants each width pair its own maximum and all adjacent steps an
edge. Each optimized pair can extend to a chain by using its conditional
law at that edge. This is a deliberately favorable capacity comparison
and involves no forecast on held word identities.

For unrestricted couplings, independently bound their maximum edit mass.
For the upper bound use the smaller of the row and column sums of minimum
marginal and neighbor mass. For the lower bound greedily assign feasible
mass to edit edges in each direction and let the leftover marginals couple
independently. The reported lower bound omits edit mass from that remainder.
An attainable rate above the observed one can mix with the independent law
to reach any intervening rate. A numerical guard of 1e-12 is applied
outward. The slope is checked using direct edge summation in audit.

Summarize equal physical groups with 2,000 group draws, all deletions
and fixed seeds 1890000 and 1890100 plus metric offsets. To exclude the
centered link jointly, require an observed excess over its legal upper
bound of more than .005, with positive lower interval and deletion minimum,
in both witnesses and both laws. Use the same threshold for a joint
excess over the unrestricted upper bound, and for a feasible unrestricted
lower bound above observation. Report the .95 results separately. A
covered bound leaves capacity open and supplies no evidence that a
forecast could learn the needed strength. Group intervals condition on
the selected fits and corpus.

## Resources and controlled qualification

For each phase expect under 90 seconds, with 300 seconds, 512 MiB and
16 MiB hard limits. Checkpoint by fold and limit progress ledgers to 4 MiB.
Preserve original failures and retire unused passes if native execution
fails. Before registration verify invented matching, empty graph and
single-partner bottleneck cases and complete separate full-size invented
producer and auditor phases.
