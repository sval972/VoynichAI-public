# E1913 - Does the line-wise score advantage survive whole-line reading choices?

## Decision

E1912 finds that drawing a spacing mode separately for each
line forecasts better than sharing one choice across a physical
group, with both using a common nested weight and identical
single-line distributions. The two native transcriptions differ
in line coverage and sometimes in spellings or spaces. Can the
advantage be removed by choosing a recorded reading separately
for every shared locus? A positive least-favorable bound would
show robustness to that specific editorial choice. A small or
negative bound would limit the claim to the fixed or less
adversarial readings. E1571 and E1883 bound other observables
over whole readings. E1902 instead requires exactly the same
letter string and cuts for its held comparison.

## Fixed data and models

Use one new producer and one auditor pass of the E008 derived
TRAIN archive at the exact registered hash. The bounded lookup
returns UNKNOWN. Reconcile with E008, E1571, E1883, E1902 and
E1908–12. Keep raw, protected and historical sources and
earlier exact passes closed. No new images, external access,
retry or backfill.

Take every locus present in both strict transcriptions, with
matching page, group and fold identities. Retain counts of
unmatched lines and record both exact word agreement and exact
unspaced-stream agreement. Each admitted option is one complete
recorded line, including its own characters and divisions.
No merging pieces of alternatives or preferring one disputed cut
as the true one. Train each unchanged E1912 component on that
witness's full other-fold TRAIN roster. Reconstruct its complete
log probabilities for each recorded reading. Use the exact
E1912 nested weight for each group from its committed closure.
No mixture weight fitting and no refits following a chosen
combination of readings. Check every matched component score
against the corresponding published E1912 numerical result at
closure using the original per-group index. Prior results
supply no target annotations to this study.

## Least-favorable evidence rule

For each reading, let d be the complete line log probability
under BEFORE minus SPELL, in bits, and n its recorded word
count. At mixture weight w define f(d) as log2 of
1 minus w plus w times 2 to the power d. For any selected
set of whole lines, the LINE-minus-GROUP group score is
the sum of f at the chosen line ratios, less f at their sum,
divided by total recorded n. Calculate the smallest possible
ratio over all recorded choices within each physical group.
Report the pure ZL and IT results on the same cohort and
the more limited choice of a single entire-group reading.

For any trial rate subtract that rate times the recorded
word count from the numerator. The negative pooled f is
the minimum over a scalar in [0,1] of Bernoulli relative
entropy to w minus that scalar times the pooled log ratio.
This exposes per-line choices between two affine functions.
Their crossing points cover the full scalar range. On each
interval minimize the remaining convex objective, checking
all boundaries. Recover the minimum group ratio by
bisection and independently by fractional updates using
feasible choices. Freeze an additional numerical guard of
1e-9 bits per recorded word on either side. At a zero or
one mixture weight the score difference is exactly zero.
The recorded option ledger supports reproduction of the
least-favorable certificate without source text.

Use at least 300 shared loci in at least 30 physical groups.
Give each group equal weight. The robust outcome requires
the mean of conservative lower bounds and every deletion
above .025 bits per recorded word, with a positive lower
endpoint under 2,000 fixed group resamples seeded 1913000.
Other supported results remain OPEN. Preserve a failed
support gate as UNASSESSABLE. This is a bound over recorded
alternatives under fixed laws. It does not cover unrecorded
readings, changes to fitting, or physical word identity.

## Qualification and compute

Check both algorithms on 230 source-free enumerated
problems, tied readings, endpoint weights, the inherited
exact partition oracle, and full-size invented producer and
auditor inputs. Use local CPU, expected under three minutes
and 4 MiB of outputs per pass, hard 300 seconds and 512 MiB.
Preserve progress by fold and any original failure.
