# E2129 — Does within-word sign pairing predict optional spaces in the other transcription?

## Exact candidate positions and targets

Use one exact derived E008 TRAIN archive with
original strict and uncertainty-policy records.
Reproduce E2124's same original ZL locus,
source identity, page/group/fold, source line
span, whole unspaced tape and JOIN subset of SPLIT.
Keep each additional SPLIT offset as an optional
position. Preserve unmatched, unchanged and
unusable ZL correspondence. Match the same
physical locus in strict IT with the exact full
typed tape. Keep only IT masks that retain all
shared cuts and use no new position outside the
complete SPLIT mask. Retain absent counterpart,
different tape, missing shared cut and extra cut
as distinct exclusions before scoring. The IT
choice at each optional offset is the held target.
It is a related transcription judgment.

## Predictors and shared information

On each of the five physical-group folds fit
only eligible ZL strict INTERIOR words outside
the group, with exact E2119 transition smoothing,
start law and pooled later-sign frequencies.
At each optional typed sign pair estimate the same
STOP, ONSET and PAIR terms. EDGES combines the
two individual contributions and FULL additionally
uses the E2119 conditional pairing correction.
FAIR gives weight one to every optional location.
The chosen cut weight is the exponential of its
bit score. The predictor sees the tape, common
cuts and optional offsets. It receives no IT
word, target role, future label, width or
line-specific selected count for fitting.

For every contributing physical group, give all
models the total number k of optional positions
marked in IT among its m candidate sites.
Normalize the product of chosen cut weights over
all k-of-m subsets. This cancels any uniform
placement intercept and directly scores the
complete retained optional IT mask. Several
candidate lines may have one optional location,
so the group-wide count supplies a meaningful
common test. E2124 shows the minimum cover does
not exclude any subset in its full corresponding
roster. Neither the actual assignment nor counts
in each line are supplied. An all-keep or all-omit
group has a single possible mask and score zero.

## Decisions and metrics

ALL is primary. INTERNAL is a companion with
at least two shared cuts before and at least one
after an optional site, restricting possibilities
to interior word roles without supplying which
optional cuts occur. Condition on its own group
count, keep source identities and no rescue.
ALL needs at least 120 optional sites in 15
responsive groups and 30 kept and 30 omitted
targets in those groups. INTERNAL needs 100
sites, 15 responsive groups and 20 of each.
Keep all total sites and groups including
degenerate counts. Report all attrition.

Use equal physical-group means of complete
paired mask log-score differences per site,
2,000 paired fixed-fit draws, all deletions and
the E2119 .02-bit margin with its established
arithmetic guard. Seeds 2129000 plus 100 per
panel, with frozen contrast order in code.
FULL minus EDGES positive and FULL over FAIR
positive support pairing gain. Opposite or
equivalent difference with EDGES over FAIR
positive supports the corresponding edge law
decision. Report open, mixed and inadequate
support explicitly. No physical truth or
semantic claim follows from editorial prediction.

## Verification and stop

Use independent exact k-subset normalizers
by selection and by its omitted complement.
Verify small complete mask enumeration, opposite
known score differences, absolute FAIR, zero
and full masks and original corpus identity.
Both full invented phases use same-tape
alternative records with IT choices of both
kinds. The 84 targeted regressions pass.
One new producer and an independent auditor
read of same exact E008 eligible TRAIN. All
prior native passes and other data, including
protected, outside, historical, raw and image
sources, stay outside scope. Hard caps 240 s,
768 MiB, 1 MiB checkpoints and 8 MiB result
per phase. Checkpoint by physical group. On
failure preserve original partials and retire
unused phases without native retry.
