# E1913 - The line-wise advantage nearly vanishes under mixed readings

## In plain language

Each Voynich transcription favors a model that draws a new
spacing rule on each line. We checked whether that advantage
depends on which transcription is used. On every shared
locus, we allowed either complete recorded line and calculated
the least favorable combination. The advantage survived when
each physical group had to use one transcription throughout.
It nearly disappeared when individual lines could differ.
This places a limit on the sharing result even though both
fixed readings favor the line model. The next question is
whether the previous unspaced line supplies evidence for
repeated complete words beyond their length and end signs.

## Frozen evidence

**WHOLE_LINE_SHARING_OPEN**, freeze
`50420be3991aa086b3f83ad80bd82bbd29cac11b`. The cohort
has 679 common loci in 43 physical groups. The witnesses
agree exactly at 423 lines and agree on the unspaced letters
at 475. The original 3 ZL-only and 896 IT-only lines are
retained in coverage accounting. Each retained option uses
its own full spelling and partition. The fits and nested
weights remain as frozen in E1912.

| LINE minus GROUP, bits per recorded word | Mean | Group resampling interval | Minimum deletion |
|---|---:|---:|---:|
| ZL on the shared loci | .07859 | [.05848, .10018] | .07529 |
| IT on the shared loci | .05474 | [.02512, .09191] | .04127 |
| Least favorable whole-group choices | .03185 | [.01194, .05289] | .02745 |
| Least favorable individual whole-line choices | .00099 | [-.01792, .02010] | -.00415 |

The primary whole-line lower bound remains positive in
20 of 43 groups. Its mean is below .025 and the resampling
interval crosses zero. The within-group conditional likelihood
comparison can therefore be sensitive to which edited lines
are used. The pure and whole-group results retain their
separate scopes. The worst-case collection need not be a
plausible single edition. The calculation supplies no
preference for a particular disputed reading and leaves
physical divisions and linguistic interpretation unresolved.
It falls below the intermediate-breakthrough standard.

## Verification and closure

AUDIT_PASS, maximum difference 1.07e-14. Verified the exact
E1912 index and component scores at all 679 shared loci in
both witnesses. Maximum width of the numerical enclosure
is 2.01e-9 bits. Verified source journals, weights and
output hashes. Producer 33.9 seconds and auditor 38.1,
below 112 MiB. The prefreeze syntax failure occurred
before any owned pass. The corrected source-free tests
exhaustively checked 230 cases and passed twice at full
size. Both exact E008 TRAIN passes closed.
[Protocol](../experiments/E1913_WHOLE_LINE_SHARING_BOUND_PROTOCOL.md) |
Closure
