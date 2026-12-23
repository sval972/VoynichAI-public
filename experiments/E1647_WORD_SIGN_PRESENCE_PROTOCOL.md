# E1647 — A word-wide sign preference at fixed complete piece margins

## Scope and exact laws

Use the pinned E008 strict derived TRAIN conversion once
per phase. The bounded checksum lookup is UNKNOWN, with
prior lineage documented in E008, E1624, E1628 and E1643.
Keep the witnesses, original source identities, exact
layout and group-excluded folds separate. Omit actual word
one. No earlier result payload, E1645 partial, protected,
raw, images or outside input.

Use the original E1628 fitted role-length width menu,
its empirical weights and eight singleton pseudo-events,
and E1624 JOINT complete piece probabilities. All models
get only literal word length, role and layout. The query's
actual width and spellings do not select plans.

For a complete piece c define h(c)=1 for i present and e
absent, -1 for e present and i absent, and zero otherwise.
Let mu be its exact JOINT expectation in that piece shape.
Given z in {-1,+1}, use the normalized piece law
P(c)*(1+z*(h(c)-mu)/2). The positive background gives positive
mass. Draw z uniformly once per word and sum both branches.
SHARED uses z on every piece. ALTERNATE uses z on odd
pieces and -z on even pieces, with indexing from one.
RESET draws independent original JOINT pieces. Each has
the exact same complete piece margins conditional on every
width path. Neighboring h values have positive covariance
under SHARED and negative under ALTERNATE when the variances
are positive. Single-piece paths are identical.

## Prediction and exact adequacy

Score complete literal word probabilities by summing all
width paths and both hidden states, where applicable. Use
all words and off-fold unfamiliar forms, with the original
E1628 200/20 and 80/15 word/group support thresholds applied
to words having a positive plan of at least two pieces.
Retain all words once supported, including one-piece words.
A winner must beat both rivals by >.02 bits per word with
paired lower endpoint above 1e-10 in both cohorts and views.
Use 2,000 fixed group draws at 1647000+10*view+cohort.

For every word compute the exact probabilities of NEITHER,
I_ONLY, E_ONLY and BOTH by combining piece categories with
set union and averaging over widths and states. Count the
same observed categories. Give each physical group equal
weight after normalizing by retained words. A law passes
the presence check only if the BOTH, marginal-I and
marginal-E rates all lie within five per 1,000 words in
both views. Other categories and direction differences
remain available. This is expected single-word behavior
conditional on the observed length and layout. E1643's
known ii miss is inherited by all three laws. No simulation
is required for these exact category expectations, and the
study does not reopen any old generative check.

Qualify exact categories and positivity, a known shared
versus alternating control, matched complete piece margins,
all 676 two-letter outcomes, hidden widths and scope guards,
actual gzip JSON Lines and complete audit retention.
Expected under one minute per phase. Hard caps 180 s,
512 MiB, 16 MiB final and 4 MiB progress. Two exact derived
TRAIN passes. Keep first failures and retire unused passes.
No retry, category, weight, threshold or source change.
No phonetic interpretation, physical units or meaning.
