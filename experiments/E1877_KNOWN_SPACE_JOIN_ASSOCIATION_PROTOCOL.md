# E1877 - Do join associations recognize a deliberately removed space?

## Decision

E1875 favors within-word association for novel Voynich spellings
at identical fragment marginals. E1876 tests recorded Voynich
cut labels and finds most of their discrimination in single
edge-sign frequencies. E1860 detects deliberately removed
spaces in a known historical edition. Test whether the specific
matched association law favors true removed spaces in that
known-answer task. If it adds reliable evidence there, it is
a more interpretable discriminator. If it does not, the E1875
preference remains a predictive spelling result.

Park applying this instrument to native spaces. Exact E013
alignment and run SHA histories miss bounded coverage. Reconcile
with E013, E1265, E1602, E1847, E1860 and E1867. One producer
and one auditor pass per derived source. E1860's passes remain
closed. No raw edition, Voynich, protected, image, outside or
prior result payload access. No native or historical retry.

## Fixed known-answer comparison

Rebuild E1860's matched synthetic removals and unchanged controls,
separately in the abbreviated and expanded forms. Each pair
shares the recorded page and literal width, with fitting-known
components, a novel complete string and plausible competing
splits. Use the exact same form, fold, matching, conflict
exclusions and support definitions. Expect 2,928 and 2,801
pairs respectively. Preserve original positives and negatives.

Use the E1860 independent two-component law and its common
fixed 50:50 mixture with shared spelling. In the fitting
runs, build E1875's paired within-word and across-word maps
on the same accepted adjacent-word opportunities. At each
possible cut, use the sign marginals of the two complete
fitting components at their exact widths. Apply the same
centered factor at strength .75. All three models retain
each complete piece marginal, the original cut law, width,
and the same spelling baseline. Compare FUSE with no join
tilt, WITHIN and ACROSS. Each model sums every eligible cut
and predicts the matched two-option assignment. Also report
each model's probability of the true cut in the positives,
using the unmodified or tilted component cut distribution.

## Frozen decision

Use complete assignment log score as primary. Require at
least 25 page events, 200 matched pairs and 500 map opportunities
in every fitting fold per form. Use equal page means, 2,000
resamples and all single-page deletions. Seeds 1877000 and
1877100 with fixed contrast offsets. ACROSS must beat FUSE
and WITHIN by .005 bits per assignment in full and all
deletions with lower endpoints above zero in both forms.
Require true-cut posterior log score against both rivals
to have point and all deletions at least -.005, and lower
endpoints at least -.005. The small threshold reflects the
known E1860 recovery ceiling. Also report accuracy, the
.8 unique-cut acceptance counts, and a symmetric WITHIN
score comparison to identify a reversed preference.
Otherwise OPEN or UNASSESSABLE. Retain all source matches
and original failures. Neither form is an independent
edition, and the true cuts here come from the intervention.

Check exact matched known cohorts, normalized joins and
fragment marginals, the true-cut posterior, tie/refusal,
known contrasting cases and both full-size invented phases.
Hard 300 seconds, 512 MiB and 16 MiB output per phase,
expected under two minutes. Checkpoint every fold.
