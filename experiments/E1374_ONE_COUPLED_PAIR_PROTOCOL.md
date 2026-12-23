# E1374 — One related pair versus a line-wide family

Cycle 60 block 4. Freeze before archived-result and TRAIN frame passes.

## Decision

E1373 found that the point-estimate strengths needed for literal repeats and single substitutions differ under the frozen line-wide family. Compare a sparse dependency that directly links at most one pair with the line-wide model, independent redraw and a one-pair bridge using the original shared-family transition. This tests a distinct dependence mechanism without fitting a new strength. Earlier E1133/E1159 use previously observed donors and change spelling predictions, while E1371 shares one anchor through all slots.

## Frozen laws

Use the exact E1371/E1372 projected tails, supplying the same original slot counts and known mask, and retaining all lines. Fit the identical off-fold base π and frozen reversible substitution kernel T. For m known slots, derive the pair probability q by taking the probability of exactly two successes in Binomial(m, 1/4), conditional on at most two successes. When the pair event occurs, choose two of the m known slots uniformly. All other slots draw independently from π. DIRECT draws the selected pair from π(a)T(a,b). BRIDGE draws it from π(a)T²(a,b), the original shared-anchor pair distribution. Redraw the whole line independently when the pair event does not occur. For fewer than two known slots both equal REDRAW. Both laws preserve every individual word marginal and are exchangeable in known slots. BRIDGE controls the change to one pair. DIRECT versus BRIDGE isolates changing the selected pair's joint law. The probability of dependence changes when the original count of family draws is truncated.

Primary scores are equal-group bits per original tail slot on the complete projected line. Use the frozen E1371 EDIT line contrasts as the diffuse comparator after checking E1372's eligibility certificate. Report DIRECT minus REDRAW, EDIT and BRIDGE and BRIDGE minus REDRAW and EDIT. Use 2,000 paired group draws, seeds 1374000/1. DIRECT_WINS requires each of its three primary contrasts to exceed .01 with a positive lower endpoint in both witnesses. BRIDGE_WINS uses BRIDGE versus all three, and otherwise label UNRESOLVED. Score ties within 1e-9 bits per original slot as ties in sign-count diagnostics. Reuse E1371's coverage gate.

Also report exact expected raw repeat and one-substitution rates for DIRECT and BRIDGE at this fixed law. Each line adds q times the selected-pair moment change to the independent expectation across all known pairs. Compare with the E1373 observed rates and the two-event margin descriptively. These moment checks do not replace full generation calibration or a word score.

## Verification and scope

Each phase reads the exact E1371 producer result, the phase-matched E1373 numeric archive and both E1165 TRAIN frames once, eight passes total. Preserve the failed original E1371 receipt. Verify fold/kernel sizes and complete source identity and opportunity conservation. Producer uses T² and multiplicity counts, while the auditor integrates both draws over the common anchor and enumerates ordered pairs. Verify full probability normalization and identical single-word marginals on invented supports. Cap phases at 90 seconds and combined output at 8 MiB. Preserve partials and retire unused passes on failure. No generation, parameter fitting beyond unchanged fold counts, old verifier replay, raw/protected text, image, external retrieval or page reading.
