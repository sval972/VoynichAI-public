# E1227 — Does better spacing probability yield better exact segmentation?

Cycle 32 block 1. Freeze before new reads. E1120–E1122 evaluated
complete spacing probabilities and some individual-gap scores with
earlier models. E1204/E1205 measured marginalized glyph scores.
E1226 measured probability of the recorded mask under the newer
spelling laws with all leaf word counts hidden. A higher recorded
probability need not make the recorded mask the model's top choice.
Test this difference with an exact maximum posterior decoder.
E1225's individual-gap scope remains closed.

Use the same E1226 cohort, supplied first word and grouped tail
glyph stream. Hide the entire tail mask and all counts during
decoding. For each candidate count K the best conditional mask is
the legal K-word path with highest E1204 spelling and stopping
weight. Add the sealed E1226 log count posterior for K and subtract
the E1205 log likelihood of the stream at K. Maximize over all
compatible counts. This is the marginal MAP mask for one line
given the leaf's unspaced glyphs. Do not use the recorded word
count, choose a separate count first, or assume independent gaps.
Use the original word-length cap and the same two spelling laws,
POOLED_FULL and AGE_SEP.

Compute exact best and second-best paths and the total weight for
each count in a segment lattice. The independent audit uses the
reverse lattice. A top pair within 1e-10 natural-log units is
reported as ambiguous and counts as no unique exact recovery.
Preserve counts, top path probability, and numeric cut positions
for unique paths, without spelling strings. Compare to the
recorded mask only after decoding. Check every reconstructed
count coefficient against E1205 and the recorded path probability
against E1226's within-count and complete-mask values. Verify
that all lines with recorded probability above one half have
the recorded unique MAP mask, allowing the stated tie tolerance.

The primary gain is AGE_SEP minus POOLED_FULL unique exact mask
recovery rate, equal physical group weighting, 2,000 paired
draws, seeds 1227000/1. Require more than .02 and a positive
lower bound in both transcriptions for EXACT_MASK_GAIN. Otherwise
MISSED. Report absolute exact-match totals, ties, counts of missed
and false cuts on unique paths, and exact count recovery separately.
This tests an operational consequence of the probabilistic model.
It neither validates the physical segmentation nor assigns meaning.

One new pass per phase and view on exact E1165 TRAIN frames and
corresponding E1193, E1198, E1205 and E1226 numeric outputs.
Preserve exact 2,137 lines, 86 groups, 75,960 tail glyphs, original
folds and exclusions. Run frame history lookups and reconcile
earlier scopes before registration. No raw, protected, historical,
image or external access. No new fit or E1225 replay.

Qualify best and runner-up recovery against exhaustive small masks,
ties across counts and within a count, all impossible counts,
age cap, and independent forward/reverse identities. Forecast
under 90 seconds and 24 MiB per phase, caps 600 seconds and
128 MiB. Preserve original failures and retire unused passes
without retries. This draft opens no payload.
