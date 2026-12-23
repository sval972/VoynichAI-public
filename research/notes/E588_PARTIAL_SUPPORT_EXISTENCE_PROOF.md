# Exact partial assignments with private unassigned sentinels

Scope: a finite supplied atom alphabet A, nonempty codeword lengths 1 through L, a supplied inventory of M units, a finite dictionary, positive observed word equations and positive requested readings. Every unit has the same unrestricted domain of D = sum(|A|^i) possible codewords. Codes are injective. No negative reading constraints, per-unit restrictions or unique-decodability condition are included.

First reject D < M. Let C contain every observed substring of allowed length, including all queried raw types (queries must use existing raw types). Assign each active unit either one concrete C value or its own private unassigned sentinel. Sentinels are pairwise distinct and cannot be chosen by another unit. They do not consume actual values outside C: an unassigned unit may eventually receive an unused value inside or outside C. Distinct concrete assignments are enforced globally.

Every exact word/raw relation is a disjunction over all nonempty allowed cuts, repeated-unit equality and local injectivity. A satisfied relation binds all units in that word to concrete values. Require at least one relation for every observed raw type and require each requested reading relation.

Soundness: a satisfying partial assignment has fully bound witnesses for every required equation. If s concrete values are bound, D >= M supplies exactly P(D-s,M-s) full injective completions, and every completion preserves those witnesses. Additional word readings may appear; positive requirements permit them.

Completeness: take any fitting full rule. Keep every unit needed by one witness per observation and by the requested readings. Each retained value belongs to C. Replace every other active assignment by its private sentinel. All required relations remain satisfied, and no concrete collision is introduced.

This proves equivalence for existence and positive reading questions. It does not identify sentinel assignments with full-key truth vectors, count distinct keys by counting solver models, or preserve statements that a word must NOT encode a raw type.

Redundant propagation: one deterministic word can encode at most one distinct raw type, so AtMost over its raw-type relations is entailed. If distinct raw-type count exceeds dictionary type count, no rule fits. If the two positive counts are equal and nonzero, the required coverage is a bijection: each word must be used, each raw has one dictionary witness, and every active unit is concrete. These extra constraints are deduced from counts. If the dictionary is larger, aliases and unused words remain allowed; do not impose the bijection.

Private sentinel IDs are |C| plus supplied inventory positions. The bit-vector width represents |C|+M possible IDs; each variable is restricted to C or its own sentinel. Because M is positive, |C| is representable without unsigned wrap. Empty observations retain a purely unspecified partial rule and its full completion capacity.

Development failures are preserved: sandbox module access prevented solver loading; restored read access succeeded. One test incorrectly expected six completions after binding three of four units in a six-value domain. P(3,1)=3 is the correct expectation; only the fixture changed before registration. No research outcome was tuned.
