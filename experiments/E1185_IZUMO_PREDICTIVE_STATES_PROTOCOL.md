# E1185 Does the exact shelf retain observable word-age information?

Registered 3 November 2026 before opening the E1184 kernel for this calculation.
Cycle 23 block 5. E1184 verified the integer minimum with compartments held
fixed. This study changes the question to observable predictive memory. The
separate TRAIN stopping and emission comparisons are closed. No parameter tuning.

## Decision and predictions

Two rivals are the exact published duration law and a law whose only memory
is the ordered compartment address. From the same neutral start, two reachable
ages at the same address with different continuation probabilities distinguish
these mechanisms on the marked output stream. If every such pair is equivalent,
the address suffices within the neutral-start support. Also compute the exact
number of distinct conditional continuation laws across all permitted starts.
That gives the minimum number of reachable deterministic predictive states for
the same known starts and observable glyph/stop outcomes. The conclusion does
not bound hidden stochastic representations or outputs with unobserved stops.

Use only E1184's audited derived kernel, SHA256
`9544023db18b1cc0dccd3e9a9b797d8cf0d5f3d3c634b5593a9460a2bb1cd9c4`.
One producer and auditor pass after history and scope freeze. The input is a
documentary model derived from the external stock including f7 contribution.
No local native data, exact-stock reread, layout schedule or old consumer.

## Methods and fixed outcome

An outcome is a glyph and its stop bit. Given a full state and outcome,
the ordinary successor follows the paper's deterministic update. Compare
probabilities of all finite marked continuations for each known start and
reachable prefix. Neutral reachability starts at `(SPACE, SPACE, 0)`. The full
system additionally starts after every positive-probability paragraph START
emission. The initial START emission probabilities are already audited in E1184.

Producer refines classes using exact outcome weights and successor classes until
stable. Auditor marks pairs with different one-step laws and independently
propagates shortest distinguishing suffix lengths through equal-probability
successor pairs. Compare every unordered pair with the final partition. Report
the number of distinguishable different-age pairs at the same address, overall
and within the neutral-start support. Primary criterion is a positive number
within the neutral-start support. Save the shortest witness suffix with exact
probabilities, choosing the lexicographically first state pair at that length.
Save shortest access prefixes for both states from neutral and verify them.
Report the class count and multiplicities with complete partition certificates.

Qualify exact one-step and delayed differences, equality under redundant state
labels, normalization, shortest witnesses and legal access prefixes. Cap 300 s
and 64 MiB per phase, expected seconds. Keep original failures and close the
scope after independent audit. No historical or language claim. Next review
cycle 23 and prioritize a distinct manuscript-relevant question.
