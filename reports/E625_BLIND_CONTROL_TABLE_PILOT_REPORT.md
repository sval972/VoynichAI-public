# E625: improved blind control recovery

## Plain-language explanation

**Question.** Does precomputing every permitted word alignment help solve cases
whose answers exist but were hidden from the search?

**Approach.** We use the same sixteen artificial controls and eighteen observed
word groups as before. Tables contain every permitted word/observation alignment;
the search must choose alignments that share one consistent writing rule.
No teacher key, old solution or guessed word meaning is supplied.

**Finding.** Twelve controls are solved, compared with six in E623. Every old
positive is recovered, and six previously unresolved controls are now possible.
Ten recovered ordinary rules also yield independently checked complete formal
unambiguous keys. All sixteen table sets are complete.

**Limits.** Four controls remain unresolved. These are artificial examples,
not manuscript translations. A found rule establishes possibility, not a unique
answer or correct language. Formal labels do not establish physical glyphs.

**Next.** The registered gate is met: complete tables for all controls, at least
seven fresh positives, and no correctness disagreement. Separately register a
native blind pilot, with independent checks and unknowns kept explicit.

## Results and independence

Fresh ordinary:12 POSSIBLE/4 UNKNOWN_CENSORED/0 IMPOSSIBLE. Constructive formal:
10 POSSIBLE/6 UNKNOWN_CENSORED. The construction verifies the selected partial
code with both remainder and product-automaton procedures, fills remaining
units with distinct observation-absent original atoms, and checks the full key.
P(D-s,M-s) is unrestricted capacity; P(F,M-s) is only a formal-UD lower bound.
A selected non-UD key never excludes another key or the family.

The independent audit enumerates all10,528 canonical alignment patterns,
reconstructs429,910 length-eligible literal word/raw pairs and all duplicate
support provenance, then checks every positive against the original dictionary,
eighteen groups, injection, alphabet and code bound. It imports neither compiler
nor search. After fresh freeze, every generating teacher key is confirmed to
remain in every complete table; teacher keys are not promoted into blind answers.
Twenty-seven fixtures pass; all five final audit gates pass.

Fresh run body 107.588973s; corrected audit 27.667838s. These
are descriptive timings, not a calibrated benchmark. Original audit failed only
at retrospective baseline comparison because it expected a nested E623 schema.
The original code/log/failure guard are preserved; V2 reads the actual
ordinary_status field and adds aggregate table-count/completeness assertions.
No fresh result was changed or rerun. Both final terminal guards are clean;
the earlier audit error was logical, with no physical storage event.

Newly recovered controls:K0000,K0005,K0007,K0008,K0013,K0015. This improvement
supports trying the solver on native unknown-word cases, not any language
ranking or decipherment claim. No native search, new corpus/image/protected
exposure, vocabulary/code-bound change, Azure, GPU, publication or contact.

Sources: [protocol](../experiments/E625_BLIND_CONTROL_TABLE_PILOT_PROTOCOL.md),
audit,
answers,
audit correction.
