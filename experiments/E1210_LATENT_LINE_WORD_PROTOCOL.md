# E1210 — Does one recurring word help predict a line?

Cycle 28 block 5. Freeze before any new input pass.

## Decision

E1208 found repeat deficits at both short lags. E1209 accounted for most of
the deficit by giving the reference the actual line inventory, which leaves
the origin of that inventory open. Test whether one latent recurring spelling
per line earns its cost in complete prediction. Independent redraws keep the
same alternative spelling law and mixing weight without shared identity.
No-copy retains the strongest position-sensitive baseline.

E1133 accumulated observed page words, E1159 tested exact and finite edit
memory with matched word beginnings, and E1207 used paid donors at fixed lags.
E1190 shared an entire spelling profile across linked lines. Here the unobserved
state is one spelling integrated over all possible words on a single line,
before any tail word is given. No historical cache, rate or donor grid reopens.
Keep the external material route separate. The current decision requires only
the existing native TRAIN cohort and likelihoods.

## Frozen laws

Supply the first word. Given its last grouped glyph, use E1205 AGE_SEP's full
proper word law for the anchor prior. BASE uses AGE_SEP at every tail word
conditioned on the final glyph of the immediately preceding word. SHARED draws
one anchor for the entire tail and at every tail position chooses BASE with
probability 11/12 or the anchor with probability 1/12. REDRAW independently
samples a fresh anchor from the same original prior at each position. Both
alternatives give the same first prediction. SHARED can change later predictions
through the posterior on the anchor. All generated last glyphs update the
BASE context. The common archived E1205 Gamma count law is charged to the
observed physical-group count vector. Score all words and their stop events
at observed boundaries. The supplied first word itself remains unscored.

The one fixed mixing weight uses the approximate scale of the E1208 pooled
adjacent repeat deficits per opportunity (.0071 ZL and .0065 IT). Selecting
the same anchor twice through the copy route has probability 1/144. This is
a design heuristic, with neither a calibrated recurrence match nor a new fit.
It can also change the first-glyph distribution. No other weight or favorable
repetition subset is evaluated.

The producer integrates the common anchor with a log sum over distinct observed
spellings and the complement of their total prior mass. Conditional on any
anchor in the complement, only the BASE route could have produced the observed
tail. The auditor uses sequential posterior prediction on this exact partition.
This partition computes the full prior integral without being given the
inventory as a predictor. Check finite-alphabet enumeration and normalization,
first-prediction equality, zero weight, complement and very small probabilities.

## Scope and decision rule

Use one new pass per phase per exact E1165 ZL/IT TRAIN frame and respective
E1193, E1198 and E1205 phase output. Frame history lookup missed the index.
Manual reconciliation through E1182 and E1207 identifies the same frame hashes,
physical folds, grouped units, f2/f7 exclusions and prior closed uses. Numeric
archives retain E1207's exact identities. No raw corpus, protected data,
images, documentary stock or newly fitted parameters enter the comparison.
Check all identities and event hashes, exact cohort of 2,137 lines across 86
witness-specific groups and 75,960 tail glyphs, and archived BASE and count scores.

Primary SHARED over BASE and REDRAW must each exceed .005 bits per all tail
glyphs and have a positive lower paired bound in both witnesses. Equal weight
per physical group, 2,000 paired draws, seeds 1210000 and 1210001. Report all
three signed contrasts and pooled effects. All conjunctions passed means
`SHARED_ADVANTAGE`, otherwise `MISSED`. A scope or verification failure means
an unassessed comparison with original partials and no retries. A positive
result would constrain a statistical production model. It would leave
historical mechanism and meaning open. No result establishes free-generation
adequacy with boundaries hidden.

Expected under one minute per phase, at most 16 MiB output. Caps 600 seconds
and 128 MiB, original partials preserved and unused passes retired on failure.
