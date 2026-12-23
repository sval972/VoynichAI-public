# E2191. Same word marginals and a shared earlier-line donor

## Complete line forecasts

Use the original E1711 role on noninitial words in each
exact strict E008 literal line. Target word count K is
supplied. Individual widths, signs and stock category are
predicted. On a literal page, the donor pool before the line
consists of every earlier original line with the same K.
No lines from later positions or other pages enter. Source
order uses the original recorded line index, independently
in each witness. All accepted target lines and every
noninitial word stay in the denominators, with empty or
single-donor pools retained as explicit Q or equal-law cases.

Q(w|role) is the normalized E2160 complete word law, trained
on three original folds. FRESH is its product across target
positions. For a given earlier donor d and strength t,
each target word has probability
(1−t)Q(w|role)+t times its equality indicator with d
at the same original indexed position. INDEPENDENT averages
this probability across all donors at each position and
multiplies across positions. SHARED averages each donor's
complete product across the line. Each full law normalizes,
and the two dependent laws have identical individual
position marginals conditional on earlier completed lines.
A partial target line updates the SHARED donor posterior
by Bayes' rule. INDEPENDENT keeps its pool mixture for
each position. The pooled target line never enters a
donor pool before it is completely scored.

Calibrate one common t using INDEPENDENT's complete held
word score on the reserved next fold, with equal physical
group weighting. Fixed menu in tie-favoring order is
0, .001, .004, .016, .064, .256 and .512. All calibration
lines remain, with at least 300 words
and six physical groups overall for each rotation.
Record full menu scores and the chosen boundary value.
Use the common choice for both laws on the fifth held fold,
without refitting on held words or changing the donor scope.

## Primary and joint adequacy

Primary complete held score is SHARED over INDEPENDENT
and SHARED over FRESH, each with equal physical-group
bits per original target word, .02-bit point and
every-deletion margin and a positive lower 2,000 paired
group-resample endpoint in both original views.
Require 1,000 full words and 20 groups, and at least
100 responsive target lines in 15 groups. A responsive
line has at least two donors and at least two indexed
positions with different words available in that pool.
This support rule uses donors without target spellings.
Keep active-only, unfamiliar and familiar companions.
Unfamiliar requires 150 words and 15 groups. Joint
adequacy also requires the unfamiliar SHARED minus
INDEPENDENT lower range/deletions above −.02 bits.
Unfamiliarity is defined by the same three-fold fit stock.

The joint rate uses responsive lines. Given the complete
target line, let m_d be the number of exact matches to
each donor at corresponding positions. The statistic is
the average across donors of choose(m_d,2)/choose(K,2).
It lies in [0,1]. Under each law calculate its exact
expectation from pairwise products. INDEPENDENT uses
the per-position mixtures. SHARED averages the pairwise
conditional products over its one donor. No simulated
cohort or selection of the best donor is needed.
For a joint result the SHARED observed-minus-expected
statistic must be equivalent at .002, with at least
100 responsive lines in 15 groups. A complete score win
with failed or unsupported joint calibration is
PREDICTIVE_ONLY. Model equality, open and nonwins remain
distinct. The statistic can test positive or negative
donor correlations without treating matches as meanings.

## Execution and custody

One independent producer pass and one independent auditor
pass of strict derived TRAIN at
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Keep E008 source identity, both original witnesses,
uncertainty, line, page, physical fold and role records.
No raw, images, external, protected data, prior result
payload, alternative word break or historical source.
Earlier exact studies and grants remain closed.
[Prior reconciliation](20261118_E2191_CANDIDATE_DECISION.md).

Qualify proper whole-line normalization and exact shared
marginals by finite exhaustive strings, equality at zero
strength/one donor and a planted coherent-versus-crossed
donor choice. Independently check the multi-position
statistic by enumerating target strings. Qualify both
complete invented source schema paths with active donor
support, fit/calibration separation, sequential posterior
telescoping, source journals and final audit. Run the 84
shared checks and independently reconstruct emitted group
scores, rates, cohorts and selected strengths.
Expected local under two minutes, 240 seconds and 768 MiB
per phase, 8 MiB decoded output each and 32 MiB total.
Checkpoint every group. Preserve original failures and
retire unused exact passes without post-read changes.
