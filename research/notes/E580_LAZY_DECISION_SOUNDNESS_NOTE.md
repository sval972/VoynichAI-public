_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Lazy existential decisions preserve the unused-word model


Local generators enumerate every cut of an equation word/raw pair within the length bound, immediately enforcing repeated-unit equality, prior bindings and injectivity. Necessary low/high remaining-length bounds cannot discard a fitting extension. Previously bound entries outside the current word remain in the private local key. They cannot silently change when switching word hypotheses. Local generators yield extensions one at a time without an intermediate solution-list cap.

The outer iterative DFS first imposes all requested equations, then covers every raw type by a fully determined lexical witness. For an uncovered raw type, every consistent complete key supplies at least one word whose local extension is enumerated. A fully bound word that does not emit that raw type cannot become a witness under any extension, so it may be skipped. Memoized states include query phase and exact partial map; future constraints and known witness sets depend only on those, making deduplication sound. Traversal order chooses work, not a preferred reading.

At a positive leaf, all observations and requested equations have fully bound witnesses. Since the universal domain has at least as many values as inventory units, every injective partial map has the exact remaining capacity P(D−s,M−s). Any completion retains those witnesses and query readings. A returned witness is existence proof, not an exhaustive reading domain, key enumeration or uniqueness claim. Unused entries may introduce additional readings.

Exhausting the finite search with no witness proves IMPOSSIBLE within this model. If the global node/state cap interrupts, return UNKNOWN_CENSORED. Node accounting includes local recursion and outer states. Cheap complete negatives use common-domain capacity, distinct raw/lexical word cardinality or impossible nonempty length. These are narrow model certificates, not language rejections. The outer stack is iterative; local equation recursion has at most128wordpositions, avoiding multiplication of recursion depth across observations/queries.

## Plain-language explanation

Instead of writing every possible rule first, the method tries to build one rule that satisfies a proposed reading and all observed words. Every previous assignment remains shared. If it succeeds, the rule is checked as an example. If it checks every branch and fails, the reading is ruled out within the stated assumptions. If it runs out of its fixed budget, the answer stays unknown. It never calls the first example the correct translation.
