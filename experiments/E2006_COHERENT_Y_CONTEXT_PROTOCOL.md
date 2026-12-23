# E2006 — Coherent recorded y probability across sign contexts

## Data and comparison

Use one producer and one auditor pass on the registered E008
derived strict TRAIN SHA b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The literal hash lookup returns UNKNOWN in the bounded index.
Reconcile through E008, E1448, E1918, E1919, E1922, E2004
and E2005. Retain all exact earlier scopes and exposures.
Read no old output archive, raw text, protected input, image
or external source. Use all E1922 strict lines in their
original pages and witness-specific physical folds, including
single-line pages. Keep lengths and page membership supplied.
Score all line starts and subsequent signs, with no query
sign, division, word count or donor given free. Use the same
E1922 other-fold mean q, Dirichlet concentration K=20,
first-pair law and alphabet. Charge complete sequences.

## Matched models

In context r, let B be the probability of the designated
EVA codepoint y, with alpha=20*q_r(y), beta=20*(1-q_r(y)).
The full Dirichlet row is equivalently B drawn from
Beta(alpha,beta) and independent residual probabilities for
the other signs drawn from the normalized subvector Dirichlet.
Define a hypothetical count S of successes in M=20 draws
from B. M equals the fixed other-fold smoothing strength.
The marginal distribution of S is beta-binomial. Conditional
on S=s, B is Beta(alpha+s,beta+M-s), while the residual
distribution stays fixed. The hypothetical draws are
latent, and never supplied, observed or estimated separately.

INDEPENDENT draws S independently at each context, one
state per context and page. This is exactly E1922 PAGE_ROW.
COHERENT draws one uniform U in [0,1] per page. Each
S is the inverse of its own beta-binomial CDF at U.
Given these counts, draw each context's row independently
under the same conditional law as INDEPENDENT. All context
marginals, including every joint set of observations inside
a single context, are identical. COHERENT aligns relatively
high and low y count states across contexts. It makes no
assumption about the intended phonetic value or word position
of y. Its exact one-context probability equals INDEPENDENT.

Given the observed path, context counts are N and y hits Y.
For that path under INDEPENDENT the posterior for S is
beta-binomial with alpha+Y and beta+N-Y. Thus the ratio for
COHERENT to INDEPENDENT at a given U is the product across
observed contexts of posterior mass over prior mass at
S_r(U). Integrate this piecewise constant function with
a shared partition of [0,1] using the exact rational
cumulative boundaries. Keep stable log ratios. The producer
updates only the changed row factors at each endpoint. The
auditor computes prior and posterior masses using rising
products and assigns a separate array of log ratios over
the common interval ranks before summing over contexts.
Neither implementation emits huge rational representations.
The comparator also retains E1922 LINE_ROW and STATIC_TWO
complete scores for diagnostic scale.

## Gate and decision

Require 40 pages in 20 physical groups per witness with at
least two contexts, each used on at least two lines and
showing both y and another sign in that page. Keep every
page and all scores if the support gate passes. No within-
page selection. Summarize COHERENT minus INDEPENDENT in
bits per complete sign, pooling signs inside a group before
weighting groups equally as in E1922. Use 2,000 paired
physical-group draws with seeds 2006000 and 2006100. Require
both means and all physical-group deletions on the same
side of a .0025-bit margin, with both uncertainty ranges
on that side of zero. The margin is smaller than the
difference E1922 saw for adapting full rows, because this
test changes the dependence of just one sign. Report
COHERENT_ADVANTAGE or INDEPENDENT_ADVANTAGE accordingly.
If both ranges, deletions and means lie inside ±.0025 the
difference is practically equivalent. Other supported
cases are OPEN. Inadequate support is UNASSESSABLE.
Report shared-versus-line and shared-versus-fixed differences
descriptively. A normalized forecast difference tests only
this positive-dependence law. No claim of a unique
mechanism, category or semantic interpretation.

## Qualification and resource limits

Verify complete probabilities on a small alphabet, identical
per-context marginals with one active context, exact prior
and posterior mass, high/high and high/low two-context
controls and agreement with direct rational summation on a
small fixture. Exercise tiny windows, overlapping knots,
high counts and both complete invented pipelines.
Checkpoint per held fold and physical group.
Serial limit 600 seconds, 512 MiB working set and 4 MiB
uncompressed output per phase. One attempt per phase.
Preserve original partials and failures and retire unopened
passes where applicable. Final verification uses only new
artifacts and receipts.
