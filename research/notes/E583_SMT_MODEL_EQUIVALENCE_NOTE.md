# Exact finite bounded-string formula

Associate one shared SMT string variable with every unit occurring in the supplied literal vocabulary. Each variable is a nonempty string over the exact graphic-ASCII observed alphabet, with length at mostL; therefore its domain is precisely the finite common codeword set. Distinct variables are constrained pairwise distinct through one Distinct expression. Each word is the literal concatenation of its unit variables, preserving repetition and order.

For every distinct observed raw string r, assert the disjunction over vocabulary words w of encode(w)=r. Repeated observations impose the same feasibility condition; requested occurrence readings impose their own shared equations, so repeated occurrences may use different words only when one codebook makes both encodings equal. Unused vocabulary is permitted; there is no converse requirement that every word's image occur.

Units absent from the entire vocabulary need no SMT variable because all queries are restricted to existing words. LetDbe common-domain size andMtotal inventory. IfD<M, assertfalse. Otherwise every injective assignment of the active variables can extend to absent units by remaining capacity, preserving observations and queries. Returned active assignments have exactlyP(D−s,M−s)full completions. This equivalence would fail for per-unit domains, additional restrictions on unused codewords or query words outside the vocabulary.

SAT supplies one directly checkable rule witness, not a preferred answer or uniqueness. UNSAT refutes the finite formula under the supplied assumptions. Native solver UNKNOWN/time/resource limits stay UNKNOWN_CENSORED. Official string-solver documentation does not guarantee general completeness; finite mathematical expressibility does not imply this implementation will decide every case within its budget.

No custom crib, literal-cut, family or lazy-decision module is imported. Direct full enumeration independently qualifies the formula/adapter on the source-free finite matrix. Qualified observed atoms are graphic ASCII only; source-language characters remain untouched opaque integer units. A broader atom alphabet needs a new explicit qualification rather than silent Unicode assumptions.

## Plain-language explanation

The separate solver receives statements saying that each character has one fixed nonempty code, different characters have different codes, and every observed word must be explained by some candidate word. All proposed readings share those same codes. A successful answer is an example, an impossibility answer is conditional on those statements, and a limited search remains unknown. This checks a method; it does not identify manuscript words.
