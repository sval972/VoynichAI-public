# E1459 — Can the q-onset profile change within a line?

Cycle 77 block 5. E1190 allowed profile changes between
lines. E1416 and the cross-witness y/q studies predicted
individual onsets from local and opening cues. This study
compares joint q-onset order under one persistent line
profile versus a possible interior redraw. An independent
slot model benchmarks whether either line profile helps.
Use fresh bounded derived TRAIN passes, without reopening
the E1142/E1147 Currier, fit or profile-lifetime grids.

Predict the binary first sign q for each interior word of
length at least two in E1165's literal frames. Supply the
second sign, raw length capped at six, whether the previous
word ends in y, and which positional half the word occupies.
All those quantities stay fixed as the target changes. For
an n-word line and zero-based position i, the first half has
2*i < n. On other physical folds fit a common Bernoulli
forecast p. Begin with (q+1/2)/(count+1), then back off along
second sign, length, preceding y, and half, with 16 previous
row pseudocounts at each level. Use all eligible training
slots, including lines too short for a redraw comparison.

Define two profiles with q probability p ± p(1-p).
IID uses p in every slot. PERSIST draws one fair profile per
line. REDRAW starts with a fair profile and independently
draws another fair profile at one uniformly selected physical
word gap with at least two eligible targets on each side.
Every eligible gap is counted, even when gaps induce the same
target split. Both profile laws and IID give exactly the same
individual slot probabilities. Neither uses target labels to
choose the transition, and the comparison is conditional on
the supplied local and layout cues.

Score only lines with an eligible gap. Require at least 100
lines, 15 physical groups and 60 observed q targets in each
witness. Retain all line identities, opportunities, excluded
counts and support. Equal-group bits per scored target with
2,000 group draws, seeds 1459000/1459001. REDRAW_ADVANTAGE
requires REDRAW minus PERSIST and REDRAW minus IID both above
.005 with positive lower bounds in both witnesses. PERSIST
mirrors that rule. INDEPENDENT_ADVANTAGE requires both losses
to IID larger than .005 with negative upper bounds in both.
Otherwise UNRESOLVED, or UNASSESSABLE_SUPPORT if a gate fails.
Conditional results constrain this one fixed q-profile law.

Four exact TRAIN frame passes. No annotation, raw, image,
external, prior numeric archive or protected access. Use
independent count tables, direct split enumeration versus
prefix/suffix products, group bootstrap and exhaustive
normalization of invented binary lines. Test the full-size
output envelope. Maximum 90 seconds and 4 MiB per phase.
Preserve original failures and retire unused passes.
