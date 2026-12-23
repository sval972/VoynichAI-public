# E303 prospective compact immutable source-row qualification

UNREGISTERED until E301 is complete, independently audited and sealed. E302's audited TRAIN census motivates exact row sharing:1031distinct probability rows/17,031contexts/4145Fractionvalues;6.817%entry ratio, not measured memory/speed. Preserve all130codepoints, rare symbols, source counts and spellings. No normalization candidate is adopted. Original E295/E297 implementations and their resource failures remain immutable.

Implement a new subclass of the qualified E297 shared-growth decoder, changing constructor source storage only. Keep model-input validation verbatim from E295; keep analyze/prepend/boundary/automaton/semiring and counter rules inherited unchanged. Every required BOS/interior source context maps to one complete positive exact-rational row summing toone; equal immutable rows and Fraction values share storage. A read-only mapping supplies identical(context,token)lookups and the same positive minimum EOS. Copy values and context identities so later source mutation cannot alter decoder transitions. No lazy missing-row estimate, alphabet folding, zero-mass pruning, float, beam, language/word-length oracle, source fit or whole-word mode.

Specialize count-row construction only for the exact unmodified UnicodeEOSWordSource class with its original bound next_probability method, matching alphabet_set and ordinary nonnegative integer Counter counts under positive exact alpha. For this narrow class, next_probability's frozen formula yields all token probabilities from a complete count vector with its row total computed once; equal count vectors share computation. Any subclass, instance method override, alternate source implementation or otherwise ineligible shape uses full generic next_probability enumeration/validation. This is a representation of the same supplied source, not an empirical smoothing choice. Record which path is used. Nonpositive/unnormalized/float/custom sources must retain baseline rejection; valid alternate sources retain exact answers.

Before execution freeze producer, subclass/helper, scientific fixtures, preparation provenance, protocol and independent audit. Reuse all692 E295 controls, both positive-EOS sources/five channels,70,048 exhaustive originals/8,312labelled paths,254source boundaries,52supported score checks at unchanged1e-6 finite-difference tolerance; all rational answers exact. All692 full scientific vectors and action/growth counters must equal preserved E297 exactly. Rebind the original16fixture class inside the new runner only, leaving old tests untouched; retain four shared-growth tests and add explicit compact-sharing/mutation/Unicode/invalid-row/fast-eligibility controls.

Independently audit every tiny-source complete transition lookup, source boundary, output/moment and derivative using E295 forward reference, not compact constructor/probability helper. Audit source-mutation isolation fixtures from their retained records/qualification tests; exact decoder mapping table must be immutable, and alloriginal context identities remain. No historical source construction measurement here: matched E301 rerun is a subsequent separately registered resource experiment after qualification passes.

Four registered gates: all692 exact evidence/moment comparisons complete and scientific vectors/action/growth counts match E297; sourceboundaries/tail/action conservation pass; evidence-only equality and52supported scores at unchanged tolerance pass; operational qualification within300seconds/1GiB. All26scientific fixtures passing with no unvalidated source fallback is a mandatory prerequisite. CPU expected seconds, under25MB output; mathematical audit up to900seconds plus prior-checksum validation. Actual-PID storage guard, stop on storage errors, checkpoint observations, reports include plain-language explanation, localcommit only. No GPU/Azure/download/native/protectedtext/publication/contact.

## Plain-language explanation

**Question.** Can identical probability rows share storage without changing any result?

**Approach.** Preserve the calculation and every character, store exact duplicates once, and compare all saved correctness controls and counts.

**Findings.** None yet; code and predictions must be frozen before testing.

**Limitations.** This may help memory and construction while expensive inference still fails. It recovers no unknown word or manuscript meaning.

**Next step.** Only after exact qualification, compare the same historical resource cases under their unchanged limits.
