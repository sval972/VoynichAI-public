# E1816 — Are the two-site failures due to stock or rate shape?

## Choice and source

E1815's complete four-form families fail all full
comparisons when their probability mass is constrained
by the recorded known stock. A failure could come from
limited word mass, or from the pattern of rates generated
by two independent binary sites. Test the latter under a
generous relaxation. Allow arbitrary independent biases,
all productive mass and any available four forms. Keep
the same IID marginal and the same recorded targets.
An exclusion here cannot be repaired by assigning more
word mass to a binary product state. An open envelope
does not construct a fixed-marginal spelling model.

One verified authored E1798 TRAIN observation pass per
phase. Exact history is UNKNOWN within coverage and is
reconciled manually with E1798–1801 and E1815. Source
hash and all old scopes remain fixed. No E008 reread,
raw, images, protected data, earlier verifier, other
results, outside access or native retry.

## Exact envelope

For each of two independent binary sites let a and b
be the probabilities that two draws have the same
symbol there. Both lie between one half and one.
For three independent word draws conditional on the
same shared state, use the exact-match pair rate s,
one-edit pair rate r and double-edit rate w around a
center. Their values are

`s = a*b`, `r = a+b-2*a*b`, `w = r/2`.

For a binary site the probability that three symbols
agree is (3a−1)/2. Applying this at both sites gives
the double-edit identity. The rate vector is bilinear
in a and b, so it is a convex combination of its
corners. The distinct corner triples are
(1,0,0), (.5,.5,.25) and (.25,.5,.25).
Include the same fixed independent vertex for each
cell. Let every supplied cell mix these vertices
freely. This contains all biased binary product-state
mixtures of the specified type. It removes word
allocation constraints and does not cover states with
more than two alternatives at a site.

## Matching and verification

Use the archived exact, edit and double-edit targets
and the established equal-group weights. Preserve
.005, .005 and .001 tolerances and every group deletion.
A verified separator rules out the relaxed envelope.
Distinguish pair exclusion and joint exclusion with a
matching pair witness. A replayed point inside the box
leaves the envelope open. Keep solver-indeterminate
panels separate. The common decision requires the
same status in all panels.

Check arbitrary rational biases by independent
enumeration of all pairs and triples. Verify the
corner combination, sparse mixtures and exact positive
and negative rate certificates. Run both complete
invented phases. Pinned local solver, hard 180 seconds
and 512 MiB per phase, checkpoints by panel set and
under 16 MiB output. No physical or historical identity,
language, or meaning inference.
