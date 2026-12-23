# E606 — Formal unique decoding for length-one/two positive encoders

## Graph criterion

Distinct nonempty codewords have length at most two. Let S contain singleton atoms; each two-atom codeword ab contributes directed edge a->b. The Sardinas–Patterson initial dangling remainders are exactly destinations of edges whose sources are in S. All nonempty dangling remainders are single atoms. Their successors follow another directed edge, and a reachable singleton codeword closes a collision. Consequently the code is non-UD exactly when a positive-length directed path starts and ends in S.

An equivalent existential Boolean formulation uses R_v for positive reachability: for every selected edge a->b, (S_a or R_a) implies R_b, and S_v implies not R_v. If no forbidden path exists, the exact reachability set satisfies these clauses. If a forbidden path exists, closure forces its terminal into R intersect S and contradicts the second clause. Disconnected cycles are allowed. This is weaker than prefix-freeness and exactly UD in this length bound. Empty partial codebooks are vacuously UD. The literal implementation returns two complete conflicting codeword parses when a path exists.

## Positive-support and fresh completion

Retain the qualified E604 dictionary-product constraints and private-unassigned representation. Each concrete assigned codeword is a length1/2 substring of an observed alternative. Add graph constraints to all such selected concrete values. Unassigned private tags are logical states, not extra codewords. No assigned pool value involving an unobserved atom is possible.

Restrict this new formulation to original alphabets with at least M atoms absent from every observed alternative, where M is the FULL plaintext unit inventory. This is a sufficient scope condition checked before solving, not a negative answer for models outside scope. Given a satisfying model, retain the words/units needed for its positive groups/queries. A subset of a UD codebook is UD. Assign every remaining unit a distinct fresh singleton. No observed codeword uses any fresh atom, so the added singleton vertices have no incident observed double edges and cannot create a singleton-to-singleton path. This gives a full formal-UD key. If s units are bound and F fresh atoms are available, the explicit singleton-only completion family has exactly P(F,M-s) members; it is a lower bound on all UD completions, not their total number. The ordinary E604 P(D-s,M-s) field still counts UNRESTRICTED positive completions, many of which may be non-UD; label it explicitly.

Conversely, any full original formal-UD key satisfying the positive observations can be projected to its supporting words/query units. Their codewords necessarily lie in the observed substring pool. Its UD subset satisfies the graph clauses; every other unit may be private-unassigned. Thus within the fresh-capacity scope, the new constraints are equivalent to existence of a full formal-UD key under the same finite positive model.

## Limits and qualification

Formal atoms are supplied transcription components. This theorem does not prove UD after rendering, correct physical glyph boundaries, human-language content or historical necessity of UD. Contextual reading could resolve non-UD strings. No alphabet reduction or unrestricted key-count transfer preserves the UD family automatically. E606 is source-free qualification; no native word or protected corpus input is used.
