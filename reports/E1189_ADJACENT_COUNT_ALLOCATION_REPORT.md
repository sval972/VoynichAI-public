# E1189 — Adjacent-line word counts, stopped at support

## Plain language

We asked whether neighboring lines tend to share fluctuations in word count
after accounting for the total across four consecutive lines. We designed three
predictions using the same totals. The first treated line positions equally.
The others grouped the four lines into adjacent or crossed pairs. Comparing the
two pairings would test whether any advantage came from actual neighboring lines.

The test required enough conservatively linked groups of four lines in both
transcriptions. IT had 251 quartets across 38 physical groups. ZL had only 19
across 12, below the required 60 quartets and 15 groups. The independent audit
reproduced those counts. We therefore stopped before scoring the predictions.
The question remains open. The next study should rely on an established supply
of eligible observations, with this exact pairing scope closed.

## Verification and closure

Freeze `d58e7a5240`. The audit reproduced all 2,257 original line identities,
1,439 admitted links, 270 disjoint quartets and 1,177 unscored lines. Every
quartet had positive excess count. ZL had 226 admitted links and IT 1,213. The
cohort had many links in aggregate, but the gate required uninterrupted runs of
four in each witness. Our design did not verify that run support beforehand.
E1115 is related. Its length reference compared permutations of intact lines
given their exact count multiset. E1189 would have predicted the ordered counts
given their sum. E1115's negative, inconclusive length-reference results remain
the only scores from those two comparisons.

Four source-free checks passed, including exact capped normalization and the
independent quartet partition. No manuscript probability, gain or bootstrap
score was computed. This outcome neither supports nor challenges the earlier
exchangeable count model. Producer and auditor each decoded 8,864,133 bytes,
using only identity, token index and admitted link fields. Both stages finished
in under a second and all four derived TRAIN passes are closed. The exact
pairing, eligibility and threshold stay frozen. No protected input was used.
See [the protocol](../experiments/E1189_ADJACENT_COUNT_ALLOCATION_PROTOCOL.md),
readiness and receipts and
exposure closure.
