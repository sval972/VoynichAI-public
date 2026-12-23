# E1541 — varying boundary strength over a line does not evade the ceiling

6 November2026,cycle95block2. **POSITION_VARYING_BOUND_SAME.**

## Plain-language account

**Question.** Could the repeated-word shortfall in E1539 disappear if the
ending-to-beginning rule grew stronger or weaker along a line?
**Approach.** Allow any advance-chosen sequence of positive strengths while
keeping the same word distributions at every position. Derive a bound for all
such sequences, check the algebra on exact invented examples, and reuse the
already reported E1539 numerical ceiling without reopening its research inputs.
**Finding.** The same ceiling applies. Variation of this kind alone cannot close
the earlier fixed-cohort gap of3.067423 ZL and3.852023 IT repeats per1,000pairs.
This broadens the mechanism constraint; it is not a new manuscript observation.
**Limitations.** The earlier group-sensitivity lower endpoints remain.665057 and
1.679045, below the required two. The result stays COHORT_ONLY. Different
initial word distributions, changing word laws, terminal selection and rules
that respond to generated words remain outside. No language, meaning,
historical process or intermediate breakthrough is established.
**Next.** Close this analytic extension and select a new manuscript prediction;
do not fit strength schedules or reinterpret the parked budget implementation.

## Proof and exact controls

Use the definitions in the frozen protocol. Each K_j preserves B; its centered
rank-one part is lambda_j*s(u)*B(v)*t(v). Products reduce to a single such part,
with coefficient beta_ij=c^(j-i-1)*product(lambda_i,...,lambda_(j-1)). Thus each
pair repeat probability is R0+H*beta_ij. For nonnegative c, monotonicity bounds
the sum by L*f_N(Lc). For negative c, each start-position sum is a finite
alternating series whose magnitudes decrease because |lambda_j*c|<=1. Its sum
lies between zero and lambda_i, so the total lies in[0,(N-1)L]. This also handles
zero strengths and c=0. Nonpositive H cannot increase repetition because the
coefficient sum is nonnegative. The result is exactly E1539's upper formula.
Convex mixtures of exogenous schedules inherit the bound. Random schedules may
depend on class,N,page and position, but cannot depend on the generated word
path or a selected stopping event. B and class stay fixed within a line.

The proof applies to the infinite stopped-word laws because all flagged sums
are absolutely convergent; no new truncation, lexicon or numerical solve is
needed. Reuse of E1539's conservative numeric enclosures is therefore valid.
No claim that a finite grid proves a continuum statement is made.

The single owned qualification completed in7.2709413s:223056exact matrix-product
entries,1089invented schedules,22608complete tails,9294alternating-prefix checks
and15rational mixtures. Marginal invariance and nonnegative stochastic rows
were checked separately. A stationary identity-memory kernel exceeds the bound;
an arbitrary initial law can exceed it even with an independent future. Those
counterexamples prevent extending the result to either rival by implication.
All calculations use exact fractions; no floating tolerance was introduced.

Protocol/code registered at de77a6cddd before qualification. Zero manuscript,
model/archive, protected or external payload reads; only authored E1539 report
reuse and owned checks. E1539's original report and closed input scopes remain
unchanged. E1540 remains PARKED_OWNED_COST_FAILURE, with no repair or rerun.
The qualification is an instrument check, not an independent historical witness.
