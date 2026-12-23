# E1456 — Do adjacent single-sign variants favor edge insertion?

Cycle 77 block 2. Select an edge-decoration mechanism versus
a general insertion-site mechanism. E1159 tested whole-word
prediction with a mixed edit channel. E1284 compared edge
and interior weighting for same-length substitutions. Here
the observable is placement of a length-changing sign on
adjacent word pairs. No causal editing direction is inferred.
The frozen shelf lane stays closed.

Use separate E1165 TRAIN frames. Consider all within-line
adjacent words whose literal lengths differ by exactly one.
Admit those where deleting one literal sign from the longer
word produces the shorter word. Supply the exact shorter
spelling, the identity of the extra sign, and the longer
word's first, interior or last line role. Enumerate all
insertion sites in the shorter word. Equal resulting
spellings combine site weights before normalization.
Keep all valid alignments for the observed longer spelling.
Do not resolve repeated-sign ambiguity.

Fit the established E1377 smoothed stopped literal spelling
law on other physical-group folds, separately by the longer
word's line role. Every alternative receives the same
full-word spelling weight across rivals. BASE has weight
one for every site. EDGE doubles the two end sites and
INNER doubles the remaining sites. Multiply each spelling
weight by its summed site weight and normalize over
distinct resulting spellings. Score the observed spelling,
including candidates with both edge and interior alignments.
This is a conditional comparison supplied with the edit and
sign, not a forecast of pair incidence or a full generator.

An informative pair has at least two different fractions of
edge sites among distinct candidate spellings. Require at
least 40 informative pairs in >=12 physical groups per
witness. Report all eligible pairs, including deterministic
cases. Score the informative subset, equal-group bits per
pair and paired 2,000 group resamples, seeds 1456000 and
1456001, E1416 near-zero rule. EDGE_GAIN requires EDGE minus
BASE and EDGE minus INNER above .02 with positive lower
endpoints in both witnesses. INNER_GAIN mirrors that rule.
BASE_GAIN requires both tilted laws to lose by more than
.02 with negative upper endpoints in both witnesses.
Otherwise UNRESOLVED, or UNASSESSABLE_SUPPORT with a failed
gate. A result can constrain the site law but does not
identify an affix, reading or historical copying rule.

Four exact derived TRAIN passes. Prior E1404/E1159/E1284
scopes retained. No raw, image, annotation, external or
protected access or nested prior verifier. Alternate
insertion eligibility, E1377's separate spelling fit and
scoring implementations, and alternate group bootstrap.
Owned tests cover first/last, interior, repeated-sign ties,
normalization and a full-size output envelope. 90 seconds
and 4 MiB per archive. Preserve failures and retire unused
passes.
