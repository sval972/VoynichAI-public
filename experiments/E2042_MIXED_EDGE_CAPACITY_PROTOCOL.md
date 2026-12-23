# E2042 — Exact edge-template activity and the mixed replacement ceiling

## Matched scope

Use one new producer and one new auditor pass on the derived
E008 strict TRAIN conversion with SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
Follow literal history and authored source reconciliation.
The original E2029 and E2041 held groups, roles, word stock,
page parities, line geometry and positive trillion-unit
packed word probabilities q remain the same. Separate
witnesses and typed/canonical graphs. Reproduce their 30,633
and 220,169 total pairs, full replacement counts and unique
site partitions. Use no older result body, protected data or
results, raw transcription, image or external source.

## Generative profiles and maximum strength

Each word projects to the prefix or suffix left after
removing a segment of length one or two at the stipulated
edge. Give each legal length equal weight. The retained part
must be nonempty. If neither length is legal, use the literal
whole form in a separate key space. FIRST and LAST have
their own complete projected key inventories.

For role r, let d_r(k) be the projected key mass under q_r,
M(k) its minimum across original roles, b the sum of M
and R(k)=M(k)/b. Let f_r(w|k) be the projected conditional
word law, g_r(w) its average under R, and let U follow R.
The complete law draws slots independently given U and A,

```
q'_r(w) = q_r(w) + A [f_r(w|U) - g_r(w)].
```

Allow any nonnegative activity independent of U and as large
as exact nonnegativity of all conditional words permits.
For a role and word, the binding negative slope relative
to q is g_r(w)/q_r(w) minus the smallest f_r(w|k)/q_r(w)
among keys with positive R. The maximum of those slopes
determines the activity cap by its reciprocal. All-zero
slopes give IID. Each word has at most two keys, so with
more than two common keys its smallest term is zero.
For smaller inventories compute the minimum directly.
The law retains original marginals for every legal cap.

For a within-page role pair the normalized covariance shift
is proportional to the second moment of A. To compute the
shift at the cap, use projection numerators h(w,k)=2*pi(k|w)
and integer d and M at denominator 2Q. Put
H_r(w)=sum of h(w,k)*M(k)/(2*d_r(k)). At activity b the
coordinate shift per q_r(w)*q_s(v) equals

```
pool*M(k)*h(w,k)*h(v,k)/(4*d_r(k)*d_s(k)) - H_r(w)*H_s(v)
```

when the pair shares k, or just the negative term when it
shares none. A replacement-only pair has at most one legal
site and shares a key only in the matching permitted edge.
Scale the result by the squared ratio (maximum legal activity / b). Hold q, line positions, role pair counts and
the known stock fixed as in E2041. No fitted activity or
single global mixture weight is needed to calculate the bound.

## Necessary rate comparison

Allow the page-parity part its own probability mixture of
FIRST, LAST and IID with any independently distributed legal
activity. For the EDGE union, sum a mode's first and last shifts
before maximizing over the two modes and zero. This retains its
off-site correction and gives the exact maximum projection for
a single linear count. Do not sum separate maxima to stand in
for that total. Record both separate-location ceilings as
secondary evidence. Also preserve each mode's interior shift.
No secondary category can rescue the primary.

For every directed pair, enclose the exact scaled covariance
in neighboring integers at denominator Q squared. Use the
same integer exposure to accumulate both bounds. Bound maxima
componentwise only after adding that mode's full site shift.
Use independently written exact rational versus integer
cross-product implementations. Carry the narrow outward
error through every group and deletion. This guards the
necessary inequality without discarding genuine small terms.

Use the E2041 support rule, at least 5,000 pairs across
25 physical groups and 50 events across 15 groups. Pool
parts by opportunities within each group and give the
groups equal weight. Require a positive residual above the
upper allowance by more than one per thousand at the mean
and every deletion, with a guarded two-thousand-draw range
above zero. Fixed seeds 2042000, +100 for IT and +10 for
canonical; offsets 0, 1, 2 are EDGE, FIRST and LAST.
All four EDGE panels must pass to exclude this edge mixture.
Other results remain OPEN or UNASSESSABLE as appropriate.
The maximum is a necessary one-statistic allowance. It
does not establish that any single choice calibrates all
coordinates, explains the code, or predicts full text.

## Qualification and limits

Certify exact nonnegativity at maximal activity and an explicit
negative conditional probability above it with equal and unequal
word marginals. Exercise small degenerate key inventories,
direct conditional-pair probabilities versus rounded moments,
off-site zeros or negative shifts, and the combined versus
separate maxima. Both complete invented archive paths and
the source-blocked real receipt schema must pass. Verify
scientific regressions and use local CPU. Hard 960 s and
768 MiB per phase; 4 MiB decoded result and 1 MiB progress.
Checkpoint every fold and group. Preserve failed original
partials and close unstarted passes at failure. No native
retry or scope adjustment. Verify new results and receipts only.
