# Explicit-witness partial-key families

The finite model supplies a plaintext-unit inventory U and the same codeword domain D to every unit. Full keys are injective assignments U→D. Candidate plaintext words are literal unit sequences. A full key is feasible if each observed raw type is the encoding of at least one candidate word. Words may be unused.

If a partial injective map already gives one fully bound encoding witness for each raw type, every injective full completion preserves those witnesses. There is no requirement that the witness be the intended word. With a universal domain, there are P(|D|−s,|U|−s) completions for s bound entries when capacity permits. These completions all satisfy the finite feasibility model.

Conversely, take a feasible full key and an uncovered observation in the search. Some candidate plaintext word encodes it under that key. The complete local word-equation enumeration includes the restriction of that key to the newly needed units, preserving prior bindings. Following such branches reaches a partial map with witnesses for every observation. Thus exhaustive search covers every feasible full key. If an admitted partial map is contained in a branch, its completion set already includes every full extension of that branch, so branch skipping is sound. Replacing stricter admitted maps by a broader admitted map also preserves the union. A cap prevents the exhaustion argument and must be marked CENSORED.

This proof concerns a cover by fully determined witnesses. It does not claim a minimum cover over all logically valid partial maps; finite capacity can sometimes force additional assignments without explicit witnesses. Returned witness maps may overlap in their full completions. Their completion counts cannot generally be summed. A single partial family may contain many full keys.

Most critically, the witness words are not exhaustive readings. Unbound entries can make other lexical words encode the same raw observation under some completions. A witness is enough to establish that a key family fits; it is not an assertion about what the manuscript says. Possible-reading and joint-message queries require additional exact constraints and separate qualification.

## Plain-language explanation

**Question.** Can we keep a large group of possible rules without writing each one down?

**Approach.** Keep the entries needed to show that some explanation works, and leave other entries uncertain.

**Finding to test.** Expanding those groups must give exactly the same valid rules as full enumeration, with none lost or invented.

**Limitations.** Groups can overlap, and their example words are not decoded answers.

**Next step.** Verify the complete small control space, then test how to ask which readings remain possible.
