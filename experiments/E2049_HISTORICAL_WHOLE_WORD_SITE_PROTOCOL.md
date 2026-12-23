_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2049 — A whole-word baseline for documented replacement sites

## Original source and matched information

Use one new producer and one auditor on the original derived E013
paired historical archive with SHA256
`3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
Before registration check literal history and reconcile E013, E1989,
E2009, E2039, E2045, E2046 and E2048. Preserve every prior closure,
Wormianus edition, Karl Gunnar Johansson, Menota 0.9.9, CC BY-SA
4.0. No native Voynich material, raw, old results, protected
material, image or external input enters.

Keep the same page folds and E2046 historical exact one-for-two
changes. Fit only the shorter recorded version of other-page
writing, using presence on a page as the type weight. Supply the
queried written form and the occurrence and direction of the exact
one-for-two operation. Its location and output stay withheld until
scoring. Each original written position can be the site. Reconcile
9,231 cases, 1,507 absent written forms, the earlier rarity
top-one counts, and six out-of-alphabet output cases. The outcome
tested is the documented site rather than literal output prediction.

## Normalized complete-word reference

Construct two compatible longer-word models. The lexical component
uses the page-incidence weights of fitting written words with the
same literal surrounding flanks and two units different from the
original short unit. Restrict to the candidates of the supplied
resulting width and normalize. The open component fits add-one
first-order transition probabilities with word start and stop.
Use the fitting alphabet and one explicit unknown category.
Absent input characters use that category in the transition law.
For candidate output, its unknown category represents unseen
units distinct from the replaced unit. Exclude the literal short
unit from the two output positions when it is in the alphabet.
The stop marker is excluded from the two ordinary emitted slots.

Compute summed site mass under the open model. At a site with
previous unit `l`, short unit `s` and following unit `r`, all
candidate prefixes and suffixes remain fixed. Divide out the
common product for the original word. The open mass is proportional
to the sum of three-edge transition products through all permitted
emitted pairs divided by the two original edges `l -> s -> r`.
Use the start or stop marker at the boundary. All candidate strings
have the same resulting width. Normalize across sites. The producer
uses inclusion-exclusion on the two emitted positions. The auditor
loops each allowed first position and excludes the forbidden unit
from its inner sum. Under a common integer row denominator the
calculation uses only exact rational numbers. Verify against direct
full candidate spelling enumeration on invented data.

Sum lexical mass by site. BASE averages the separately normalized
lexical and open laws with equal weights when lexical support is
present, or uses open alone otherwise. All site masses are positive.
Retain whether any lexical candidate is present, how many sites
have lexical support, and whether the exact historical longer form
appears in fitting written stock. These coverage diagnostics do
not restrict scoring.

## Site cues and decision

Take the independently established E2046 written-only replacement,
insertion and scarcity site distributions, with the same query type
subtraction. Multiply BASE by either edit distribution divided by
scarcity and renormalize across possible sites. This adds just the
cue relative to scarcity. Keep the two compared edit cues at the
same baseline and unchanged strength. Measure BASE versus SCARCITY
as a reference-strength diagnostic. Record exact site choices and
abstentions separately. The target label is the held documented
location.

Use all marked cases as primary and absent types as secondary.
Require 100 cases in 25 pages and 100 differing site probability
vectors in 25 pages for each contrast. Weight page events equally
after averaging their cases. Use 2,000 fixed resamples, seed 2049000
for all and 2049010 for absent types. Offsets 0, 1, 2 and 3 are
REPLACE/BASE, INSERT/BASE, REPLACE/INSERT and BASE/SCARCITY.
A win requires the point and every page deletion exceed .02 bits
with a positive resample lower bound. Negative and equivalence use
symmetric rules. The primary rate verdict requires a replacement
win over BASE and its insertion foil. Preserve all nulls, negative
directions, open and unsupported cases.

Verify both complete invented archives, exact spelling sums,
negative supports, open fallback and the actual invented completion receipt.
Use local CPU, 480 s and 768 MiB per phase, 4 MiB decoded result
and 1 MiB progress. Checkpoint each fitting fold and scored page.
Preserve original failures, retire unused passes on native
failure, and verify new results without opening inputs.
