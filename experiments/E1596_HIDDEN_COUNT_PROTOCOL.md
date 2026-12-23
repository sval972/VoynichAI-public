_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1596 · Recover the local word count without supplying it

## Exact sources and observation

Use the E1594 audited result and E008 owned TRAIN conversion ledger once
per phase. Both digest history lookups returned UNKNOWN. Reconcile E008,
E1588, E1594 and E1595 scope and exposures. Rebuild the exact 3,063 consensus
tail words, 2,622 adjacent windows and supplied 338-type inventory. Grouped
units remain separate in each original witness. No protected, raw, image,

From each complete agreeing retained tail, form every one-word span and
every adjacent two-word span, omitting any that covers the entire tail.
Supply whether the span touches the left or right retained-tail edge, the
joined literal sequence and both joined grouped sequences. The supplied edge
roles describe the span and do not give the recorded word count. Try both
counts and every internal literal cut using the fixed supplied vocabulary.
Each candidate must reproduce all three complete sequences. Match ambiguous
spans before inspecting the recorded mask. If the recorded mask is outside
the inventory, retain the disposition and omit scoring. Both counts must
be available to every scored window. Use all eligible spans, with no novelty
restriction. The original boundary consensus is the scoring reference and
can share transcription error.

## Matched length and count probability

Learn one shared count prior from eligible off-fold spans whose words are in
the supplied inventory. The coarse prior conditions on the two edge roles
with a half count per outcome. The fine prior conditions on those roles and
the exact three total lengths, with eight coarse pseudo-events. All fits
exclude the query fold. Learn the same role-conditioned word shape and
word-type marginals as in E1595, using its unchanged half counts. The two
count options share the same supplied alphabet, vocabulary, word shapes and
joined sequences. No word-count target, mask or new language source is given
to the fit from the query fold.

COUNT distributes its count prior uniformly over the candidate masks of that
count. LENGTH uses a product of role-conditioned length-triple probabilities
with uniform spelling within each shape. SPELL uses other-fold word frequency
within the same role and shape. LENGTH and SPELL divide each product by the
full probability of the exact total length triple under that count before
multiplying by the common count prior. Their length normalizers are identical.
This supplies the total lengths once. Finally normalize over all complete
masks and sum their probability by count. The finite posterior permits both
counts and preserves uncertainty about internal cuts. Candidate roles are
derived from the supplied span edges and the proposed count.

## Gates and outcomes

Require at least 30 observed-one windows in 12 physical groups and 16
observed-two windows in eight groups. Keep both strata and all unscored
support. On nonpass return `UNASSESSABLE_HIDDEN_COUNT_SUPPORT` without scores.
Otherwise compare correct-count log probability in equal-group bits, separately
by true count. Use 2,000 paired fixed group draws at seeds 1596001 and 1596002.
A law is favored only when it beats both rivals by .05 bits and positive
95% lower endpoints above 1e-10 in both strata. Otherwise return unresolved.
No mixture of counts, role subgroup, cap or spelling choice may rescue a
nonpass. Retain count decisions, ties, and full-mask ranks as diagnostics.

This conditions on a supplied inventory that includes query-attested words,
known span endpoints and a pair of related readings. It does not evaluate
missing-language refusal or decoding an entire string without anchors.
No finding establishes an actual physical gap, grammar, language, or meaning.

## Verification and limits

Check exact normalizers against finite enumeration, actual gzip and JSON
Lines inputs, both recorded counts, strict fold isolation and saved complete
audit output. Test the length double-charge counterexample. Preserve all
partials and retire unused passes if any guard fails. No native retry.
Expected under one minute per phase, hard 180 seconds, 512 MiB, 16 MiB encoded
result and 4 MiB progress. Checkpoint geometry, each fit, and final score.
A retained-output serialization correction cannot change scope or inference.
