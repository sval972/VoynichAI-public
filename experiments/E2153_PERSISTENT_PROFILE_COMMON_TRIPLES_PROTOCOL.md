# E2153. Within-word persistent spelling profiles versus exact matched triples

## Question and scope

The E2151 symmetric core can forecast held spelling
better than an exact pair product by retaining structure
across three fragments. Does a persistent word-level
spelling profile carry useful evidence across more than
three fragments? Compare a persistent mixture of two
pair-transition profiles and a local replacement with
exactly the same starts, stops, initial two- and
three-fragment path probabilities and stationary pair
and triple distributions for continued choices.

Use one producer and one auditor pass each on the
exact E008 strict derived TRAIN archive
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`,
and E1142's derived TRAIN annotation frame
`results/E1142/v1/metadata_frame.json`, SHA256
`ffda77b23b38d7e12283004325f73e49f9bec8b07fb2493285919c8a215ad0a0`.
Use E1723's exact locus, view, group, page, original
fold and classification joins. Both views remain separate.
The scored text and original role/group folds retain
the E2089/E2151 scope of 5,000/12,676 noninitial slots.

Recorded Currier A/B annotations may inform fitting on
other physical groups only. The held class is absent from
all predictions. Unknown and mixed labels retain their
status, contribute to the common pooled fit and remain
in the held cohort. Never assign those training words to
a profile. The categories are study annotations. No
language, scribe or subject is deduced from them.

History lookups cover E008
and E1142.
Reconcile E1142/E1143, E1317, E1387, E1392, E1723,
E1978 and E2151 authored exposures and closures.
Prior exact passes remain closed. A bounded lookup
does not establish first use or independence. No
raw annotation, archived numeric result body, VAL,
FINAL, provider TEST, images, historical or outside
source enters this test.

## Common fits and model difference

Within each role and fold, require each of A and B
to have 50 eligible fit words in four physical groups.
If any necessary fitting cell fails, retain source and
support ledgers and make no predictive comparison.
Use E2089's pooled fragment inventory, start distribution
and order-two stop probabilities for all grouped models.
Keep E2151's shared typed width and familiarity budgets.

For each known training cohort h, use E2149 to form
the minimum pooled completion of its actual open triples.
Add the original positive symmetric prior shape from all
role fit edges, with 20 count units per nonzero ordered
pair in this cohort. Normalize the completed outgoing
pair distribution to P_h. Its single-fragment margin
is p_h. The annotated group count plus one in each
cohort gives the prior weight w_h after normalization.

The common pair law is R(a,b)=sum_h w_h P_h(a,b),
with single-fragment margin S. The common triple law is
J(a,b,c)=sum_h w_h P_h(a,b) P_h(b,c)/p_h(b). Check
both margins of J against R. These are stationary
continued-choice laws. The recorded word entrance and
stop use the same separate pooled fit in both arms.

PERSISTENT uses the same pooled first-fragment probability.
Conditional on first fragment a, allocate hidden profile h
with probability w_h p_h(a)/S(a). Keep h for the rest
of the word and choose each continued fragment by the
corresponding P_h over its previous fragment. Include
the mixture probabilities when summing latent spelling
paths. LOCAL has the same first-fragment probability,
chooses its second fragment from R(a,b)/S(a), and makes
each later continued choice from J(a,b,c)/R(a,b).
The models then have exactly the same probability for
every stopped path containing at most three fragments.
They can differ once the fourth fragment is reached.
Verify the short-path tensors per fit and equality of
width and calibrated surface probabilities at typed
widths up to three. Sum all supported latent paths.

PAIR is the exact pair product at R. CORE fits the
reversal-symmetric input from the pooled open triples
at R, checking E2151's log-skew decomposition and
full common margins. Use the same first-pair law
for all grouped rivals. Include TYPED2 and CAL_CLOCK.
Calibrate all laws at the same typed-width distribution
through width 48 and the same width-specific familiarity
probabilities. Neither is supplied for a held word.

## Frozen assessment

FULL requires 1,000 words in 20 held physical groups
and UNFAMILIAR requires 150 in 15. If PERSISTENT over
LOCAL and over CAL_CLOCK is positive in both panels
and views, retain this evidence for persistent dependence
beyond the exact shared triples. If PERSISTENT is
equivalent or worse than LOCAL and LOCAL beats CAL_CLOCK
in all four cells, prefer LOCAL for these fits.
Otherwise keep OPEN_OR_MIXED or UNASSESSABLE.

Preserve LOCAL over PAIR as a diagnostic of whether
the common mixture triple structure has useful two-history
information. Compare PERSISTENT and LOCAL with CORE and
TYPED2 on identical held words. Also report the exact
repeat residual at previous same-role anchors within
a page and the common unfamiliarity residual.

Use equal-group bits, 2,000 paired resamples, .02 point
and all-deletion margin and seeds 2153000 plus 1,000
per view, 100 per panel and the contrast index. Use
.005 repeat and .05 unfamiliarity tolerances, seeded
2153500 and 2153600 plus the view offset and model
index where relevant. Distinguish predictive comparison
from the repeat diagnostic. Fixed-fit intervals omit
model and selection uncertainty on adaptively reused TRAIN.

Both full invented producers and auditors must pass
before intake, including exact short-path matches,
planted four-fragment divergence, separate annotations,
real-scale support and output checks. Run 84 scientific
regressions. Local CPU only, 240 seconds and 768 MiB
per phase with 8 MiB encoded results and 1 MiB progress.
Checkpoint each fit and held group. Preserve partial
outputs and retire unused passes after an actual phase
failure. Both exact passes per source close after use.
