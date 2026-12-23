_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1642 — Carry a typed sign across a hidden piece junction

## Scope and common information

Use only the pinned E008 strict derived TRAIN conversion once
per phase. The bounded checksum search is UNKNOWN. E008, E1624
and E1628 identify the exact prior lineage and closures. Keep
original conversion spans, folds, every retained word and both
separate transcriptions. Omit actual manuscript word one. No

Use E1628's common learned width-vector prior, including the
same eight singleton pseudo-occurrences, and E1624's JOINT
whole-piece distribution for each shape. Fit all counts from
other physical folds. At prediction all models get only literal
word length, role and the fixed layout. Sum complete probabilities
over the same width paths. Actual width support is diagnostic.
No prior or following observed word is given.

## Exact pair construction

For each ordered adjacent shape pair count literal terminal a
and initial b in fitting pieces. Let Q be their empirical joint
law, with marginals u and v. Let m and n be the terminal and
initial margins of the original JOINT complete piece laws.
Set alpha=min(1/2, min over positive u of m/(2u), min over
positive v of n/(2v)). Use alpha=0 with no empirical pairs.
Let ru=m-alpha*u and rv=n-alpha*v. They are positive and both
have total 1-alpha. The normalized pair laws are

- CARRY = alpha*Q + ru*rv/(1-alpha).
- LATENT = alpha*u*v + ru*rv/(1-alpha).
- RESET = m*n.

No cells, pseudocounts or strength selection from query spelling.
All have exact row and column margins m and n. Starting with the
usual first piece, each law samples the next initial sign from
its pair row conditional on the previous terminal. It then
samples the rest of the piece from the unchanged JOINT conditional
law. For every fixed width path this preserves every complete
piece marginal inductively, including at internal cuts. Empty
pairs reduce exactly to RESET. CARRY adds direct pairing
information to the latent component and the fixed residual.
The reset model uses the original E1628 complete literal law.

## Frozen decisions and resources

Use the same ALL/NOVEL support counts and physical groups as
E1628. Require a fitted multi-sign width option in the support
calculation. Also report the number of query words with at
least one width option containing a nonempty fitted pair,
as a diagnostic. Score all supported words, not only those
with different likelihoods. Require CARRY over both rivals
by more than .02 bits per word with both paired lower endpoints
above 1e-10, in both views and both cohorts. Use 2,000 fixed
group draws at 1642000+10*view index+cohort index.

Generate 39 whole-layout cohorts per law and witness at
1642100+1000*view index+100*law index+draw. Use exact integer
categorical draws. Keep E1628's i duration and separate
adjacent repeat and substitution adequacy rules with CARRY
as the proposed law. Report e separately. Keep hashes and
group counts. A predictive win and failed generation do not
certify a production mechanism. The generator has supplied
literal lengths and independent words, no layout/meaning
model or inferred physical piece boundaries.

Qualify complete probabilities on owned alternate paths,
exact complete-piece marginals, known paired and independence
cases, fallback, conditional draw replay, support refusal and
actual gzip JSON Lines. Bound the invented scale trial and the
native passes before opening source. The invented scale trial
uses 5,000 and 12,676 words with three cohorts per law and view
in each phase. Forecast as preparation plus 1.35 times thirteen
times the measured three-cohort generation time plus 15 seconds
of reserve. Admit if both forecasts are below 180 seconds,
peak under 384 MiB, and all cohort hashes agree. The trial caps
are 120 seconds and 512 MiB, with no post-input cap change. Hard caps per native phase 180 s, 512 MiB,
16 MiB final and 4 MiB progress. Checkpoint each completed law
and view. Preserve first failure, retire unused passes, no retry.
