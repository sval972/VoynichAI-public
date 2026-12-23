# E2177. Which sign changes among interrupted one-symbol returns?

## Question and source

E2172 found an excess of different words one symbol away from
the earlier word after a single different shape. E2174 showed
that weighting whole-word redraw could overpredict the rate of
those events. This experiment supplies the occurrence of a
one-symbol outcome, then tests how three defined laws predict
the particular site and complete resulting word. A knob that
changes the total event rate cannot change these conditioned
probabilities.

Use one exact strict E008 derived TRAIN read per independent
phase, results/E008/v1/converted_loci.jsonl.gz at SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
[History and original scope](20261118_E2177_CANDIDATE_DECISION.md).
Keep the original two transcriptions separate, page and physical
group identities, original E1711 roles and original noninitial
word order. Reproduce E2172 complete census on every original
same-role window: width and q/y shape at the ends agrees and
the middle shape differs. Retain every census case. Only
distinct one-symbol observed outcomes enter these conditioned
scores. No raw material, uncertainty policies, other historical
source, reused, heldout, image or older exact scope enters.

Fit the same E2160 grouped Q with E2164 complete shape and
mask law, using the same three original fitting folds as
E2172, held fold and next reserved fold. No calibration of
episode, donor, actual site distribution, site class or reuse
fraction on target rows. Score all complete eligible one-site
alternatives, including unfamiliar words.

## Three normalized predictions

For the earlier word u and an eligible single-sign site j, let m_j
be the total Q mass of the words differing only at that site while
keeping the supplied shape. Let p=Q(u). The alternative sets are
disjoint across sites. If m_j=0, the site cannot change under the
given markers and width. At a site with m_j>0 all three laws give
each allowed new word v relative probability Q(v)/m_j.

- MASS selects a site in proportion to m_j. It is the fresh law
  conditional on the one-symbol event.
- ONE_STEP first chooses any typed site uniformly in the original
  E2164 redraw, then conditions the draw on a valid spelling change.
  The weights are proportional to m_j/(p+m_j).
- UNIFORM chooses a legal site uniformly and draws from its valid
  different spellings. Each site with m_j>0 has the same weight.

Site and full-word probabilities must sum to one. Return every site
mass, site model probability and actual log score. The producer
constructs valid signs from q/y edge conditions and the auditor
independently filters full replacements against the shape. Cross-check
direct masses with E2164's full one-hole probabilities. Store indices
and diagnostic masses with hashes of exact windows. Do not publish
or infer meanings for the literal forms.

## Support and decision

ACTIVE includes at least two feasible sites and a greater than
1e-8 difference in any eligible site's candidate probability across
the laws. Apply this using the full predicted site vector, before
using the actual changed index. FULL reports all observed distinct
variants, including deterministic site choices. WITHIN_LINE and
UNFAMILIAR restrict the active outcomes. The respective minimums
are 40/14, 45/15, 25/10 and 18/8 scored targets/physical groups.
Report original counts and support failure. Edge/interior and width
counts are descriptive only.

Compare complete word log probabilities with the same margin of
0.02 bit, equal physical group weighting, 2,000 fixed resamples
and all group deletions. A model wins only if it beats each other
arm in both ACTIVE transcriptions. Keep signed directions, practical
equivalence, open, and unassessable outcomes. This conditional test
can select between declared site allocations. It leaves absolute
event probability, physical writing direction and meaning open.

Expected local compute under two minutes, 240 seconds cooperative
and 768 MiB per phase, 8 MiB encoded output each and 32 MiB total
package. Checkpoint by original physical group. Finish both full
invented paths, independent evidence verification and 84 scientific
regressions first. Preserve original failures and retire any unused
precise pass if the native phase stops.

Reproduce the evidence check with
`python -B -m results.E2177.preparation.verify_outputs`.
Use `--owned RUN_ID` for a saved rehearsal.
