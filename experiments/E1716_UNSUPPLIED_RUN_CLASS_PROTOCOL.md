# E1716 — Does the single-run component help when no class is supplied?

## Bounded decision

1. Remove the class oracle. E1712 finds a two-phase clock
   score gain for i. E1715 shows scaffold transfer helps in the
   same known class, with whole-word novelty still unresolved.
   A component can be valuable without knowing which target
   belongs to its class if its normalized contribution improves
   all-word forecasts at the same class probability. A separate
   calibrated law tests the rate at which the class is chosen.
2. Park another fit to the supplied run cohort. E1112 already
   compares full words for a q factorization. E1536 forecasts
   full spellings from other lines. The current held-out target
   is every retained word, with an explicit internal run class
   and a shared earlier-page memory rule.
3. Park protected and outside access.

## Complete laws and common data

Use one exact E008 derived TRAIN pass per phase. SHA history
UNKNOWN, reconciled with E008, E1112, E1536 and E1712–15.
Keep strict ZL and IT separate, all retained lowercase words
and actual first-word exclusion. Supply only the observed
retained positions, their roles and page/source order. Do
not supply length, class, spelling, first/last sign or target
membership in the fitting stock.

BASE fresh probability is half group-balanced empirical
whole words by role and half a stopped first-order letter
law using the E1112 smoothing hierarchy truncated at one
previous sign. Fit off physical folds. The class C is all
words with exactly one maximal internal i run and no other
i. Obtain BASE's full C probability by summing the empirical
part and solving the finite absorbing Markov equations for
the letter part. Audit using a separate bounded recursion.

MATCHED replaces BASE's conditional law inside C with the
E1715 THREE scaffold and CLOCK law, at the same total C
probability. Keep BASE exactly on the complement. CALIBRATED
uses the same conditional laws and learns the class frequency
by role, giving fitting groups equal weight and half a pseudo
group in either class. The E1715 fresh class calibration here
sets its internal memory weight to zero. Earlier-page memory
is supplied only by the common complete-word layer below.

Every law uses the same common probability of copying one
earlier retained word on the page, selected uniformly by
occurrence. Fit this weight with BASE under nested physical
fold exclusion on the E1713 grid. Keep this weight frozen
across laws. Score observed earlier words and generate using
only each law's own earlier output. Share the memory draws
and the MATCHED/CALIBRATED class and conditional draws.
Outside C, sample the normalized BASE complement. No target
class or duration is supplied to generation.

## Decisions and limits

Full support 500/20, C support 200/20, full novel and
novel C support 80/15 words/groups, both witnesses.
MATCHED must beat BASE by >.03 bits per full word and per
C word with positive lower endpoints in both views. Report
the novel effects separately. Compare CALIBRATED with
MATCHED on full prediction at the same criterion. Use
2,000 equal-physical-group paired draws.

Generate 39 complete cohorts per model/view. Joint criteria
are C rate, within-C S2 and S3, mean complete width, all-word
off-fold novelty, original adjacent exact repeats and
adjacent same-scaffold different-width i pairs. Require
native and simulated i support and at least 30 native
adjacent C pairs in ten groups. Native values must fall in
the finite ranges and within .02/.05/.02/.5/.05/.005/.005
of the medians respectively. Report every failed component.
Retain explicit missing-group dispositions for run moments.

Qualify independent class mass, exhaustive short-word
controls, normalized mixtures, complement identity,
group exclusion and full-size invented forecasts and
generation. Expected under two minutes per phase, hard
180 s, 512 MiB, 16 MiB final and 4 MiB progress. Bound word
sampling at 256 signs for the stopped law, and complement
rejection at 10,000. Preserve original failures and retire
unused passes. No earlier payload, raw, protected, image
or outside access. No meaning, physical unit, historical
order or language inference.
