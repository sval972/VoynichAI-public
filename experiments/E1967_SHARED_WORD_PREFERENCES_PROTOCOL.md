# E1967 - Shared line and page preferences at the same word probabilities

## Question

Independent draws at E1962's complete-word local probabilities
miss many exact matches between lines. E1965 shows that a
donor-absent diagnostic is sensitive to typed coverage. E1966
shows that known writing can also exceed the tested independent
ceiling. A static preference shared across separate lines could
raise recurrence. So could mechanisms outside such a model.
Test a specific page-shared latent distribution against
independence and an equally parameterized line-only law.
The latter two have the same expected cross-line recurrence.
PAGE and LINE have the same distribution for any single line.
This comparison tests where sharing occurs without changing
any one-slot probability or fitting a recurrence parameter.

## Scope

One producer and one auditor pass of E008 strict typed TRAIN,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Literal lookup UNKNOWN_IN_INDEX_COVERAGE. Manually reconcile
E008 and completed E1962, E1963, E1965, E1966, E1174 and
E1772–73. E1174's different character-row generator was
parked. E1772–73 give actual pair identities to predict
a third word under matched pair laws. Neither scores a whole
held familiar cohort at the frozen E1962 complete marginals.
No old pass is reopened. No raw text, compiled grammar, image,
protected, historical or outside source enters.

Use the original E1962 width, role, true familiarity and
whole-line layout of every retained literal page. Require
two lines per side of the original ordinal parity.
Fit outside the target physical fold, separately by witness.
Actual familiar donors come from the opposite parity. Each
side is held exactly once. No word identity on a held side
enters its prior or its supplied donor list. The two parity
scores are reciprocal conditional comparisons and need not
multiply to a complete unconditional page likelihood.

## Frozen laws

For each held parity, width and role let Q0 be E1962 JOIN,
m the count of familiar donors in the cell and c(w) their
word counts. Take the Dirichlet parameter for w as
alpha(w) = 20 Q0(w) + c(w). Its concentration is 20+m
and its one-slot probabilities equal E1962 LOCAL exactly.
INDEPENDENT uses the product of these one-slot probabilities.
LINE uses independent draws of the latent Dirichlet law
by typed literal line and cell, integrating out each latent.
PAGE uses one draw per cell and held parity shared across lines,
integrating it out. Cells at different widths and roles
remain independent. Each Dirichlet vector likelihood is exact
as a ratio of rising factorials. The sequential audit formula
uses counting order only to evaluate an exchangeable density
and implies no historical writing direction.

Report full held joint bits per familiar slot with no given
half. For two distinct held lines at the same width and role,
the PAGE same-word probability for w is
p(w)^2 + p(w)(1−p(w))/(21+m). Other width/role pairs keep
the independent probability, including zero for unequal widths.
LINE and INDEPENDENT cross-line probabilities are identical.
Sum total and donor-absent matches over actual held geometry.
Donor-absent identities are familiar but unobserved on any of
the opposite same-page donor lines. All familiar distinct-line
pairs contribute to both denominators. Report donor-present
rates descriptively. None of these rates was used to fit m,
the concentration or the outcome thresholds.

## Decisions and resources

Before aggregation require 200 same-cell distinct-line pairs
with at least two possible word forms in 25 physical groups
per witness. Use equal physical groups and the established
partitions, 2,000 draws per contrast with seed 1967000 plus
100 per witness and fixed offsets. PAGE score evidence requires
beating both rivals by .02 bits at the point and every deletion
with positive lower endpoints in both views. LINE score evidence
is the symmetric comparison. PAGE_JOINT requires both PAGE score
wins and its total plus donor-absent repeat residuals equivalent
to ±1 per thousand at point, all deletions and ranges in both
views. Otherwise report PAGE_SCORE_ONLY, LINE_SCORE_ONLY, OPEN
or UNASSESSABLE. A score improvement need not identify a true
historical latent distribution or calibrate exact repeats.

The source-free check sums normalized joint probabilities on
complete small supports and compares analytic and enumerated
moments. Run and audit the full invented path with planted
across-line concentration. Native phases each stop at 360
seconds, 512 MiB peak, 4 MiB result and 1 MiB progress.
Checkpoint by physical group, preserve first partials and retire
remaining passes after failure. No retry or backfill.
