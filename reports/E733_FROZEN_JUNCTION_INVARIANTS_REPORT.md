# E733 — Frozen rule-path failures and weak first-sound controls

16 October 2026. COMPLETE; this single retrospective diagnostic is CLOSED.
P0/D1/D2 pass. E732's rules, counts and outcomes are unchanged.

## Plain-language explanation

**Question.** Why did 319 supplied annotation blocks fail the fixed rules,
and how demanding were our artificial negative controls?

**Approach.** We examined every allowed rule path without changing the rules.
For each input word, we found the parts that no allowed path consumes. Those
parts must survive in the output. We then checked the existing targets and
the already frozen first-sound controls against that necessary condition.

**Findings.** All 319 failed blocks require changing material that this fixed
inventory always preserves. Choosing a different existing rule path cannot
fix them. Also, an unchanged beginning of the first word already rejects 146
of the 147 negatives paired with successfully matched changed blocks.

**Significance.** The failures are not simply a failure to choose the best
existing rule. The negative control was mostly easy, so its zero-match result
provides little additional evidence of strong linguistic selectivity.

**Limits.** A preserved part can include a word ending when this inventory
has no rule for that ending. These results do not prove an internal word
change, an annotation error or a universal limit of Sanskrit joining rules.
They describe this fixed inventory and these supplied word forms only.

**Next step.** Keep this diagnostic closed. Test a different difficulty:
remove the supplied word sequence while keeping an explicitly declared
vocabulary oracle and known sound units. Count alternative segmentations,
rather than claiming that one possible reading is the correct one.

## Method and independent audit

Inputs were all 526 E732-ready blocks. The other eight retain their previous
not-run dispositions. For each supplied-word sequence, source-only forward
and backward counts measure how many complete labelled derivations pass
through each rule edge. These integer contributions give exact counts of
derivations that consume each input position. They are not probabilities.

Positions consumed on no allowed path form maximal protected runs. Every
output admitted by this fixed relation must contain those runs, in order,
as nonoverlapping contiguous pieces; gaps between pieces are allowed. This
is only a necessary-condition relaxation. It does not assign a unique target
alignment or change any source rule.

The independent verifier imports no producer invariant helper. It propagates
exact path counts and all-position consumption sums directly, using a different
calculation from the producer's forward/backward edge products. It verifies
6802 arcs, 23784 source positions, every block's old source-only count, all
derived runs/embeddings/prefixes and all 207 existing matched witnesses.
All 16 scientific fixtures pass; there were no censored diagnostics or disk
events. Producer CPU time was about 3.598 seconds; the audit completed in
about13seconds including its guard. No new corpus/source or model fit.

## Frozen failure partition

| Existing E732 outcome | Blocks | Necessary-condition result |
|---|---:|---|
| Compatible identity or changed target | 207 | Protected runs preserved |
| Incompatible changed target | 319 | At least one required run cannot be embedded |
| Incompatible target with preserved runs | 0 | None observed |
| Vacuous protected-run set | 0 | None observed |

Thus all 319 changed failures have a source-mandatory-run obstruction, and
all compatible targets respect it. This does **not** mean that every possible
boundary transformation would fail: adding different rules or changing supplied
forms can change which positions are protected. Neither change was made here.
The obstruction may concern an ending or beginning as well as a word's interior.
Its linguistic cause remains unassigned.

## Why the negative controls were weak

| Frozen subset | Blocks | Negative rejected by first protected prefix alone | Mutation lies inside a prefix that actual target satisfies |
|---|---:|---:|---:|
| All ready blocks | 526 | 524 | 436 |
| Changed actual matches | 147 | 146 | 146 |
| Changed actual failures | 319 | 318 | 230 |
| Identity blocks | 60 | 60 | 60 |

The first supplied word has a nonempty guaranteed prefix in 524 blocks. All
524 existing negatives violate it. In 88 failed actual targets, the actual
target already disagrees with that prefix; those are separate from cases
where only the artificial mutation breaks an otherwise agreeing prefix.

For 146 of the 147 successful changed examples, the simple initial-prefix
condition is enough to reject the paired control. The remaining matched
case's negative still fails E732, but that rejection is not explained by a
nonempty protected initial prefix. No alternative negatives were generated,
and no old score was revised.

## Interpretation and disposition

This strengthens the explanation of a limitation, not a decipherment claim.
The source-derived relation admits 147 changed supplied annotation blocks,
while many failures need a change outside its permitted consumption positions.
Its previous first-sound controls mostly exploited an elementary invariant.
Both findings remain conditional on known word forms, word boundaries, sound
units, a limited source inventory and uncertain annotation provenance.

No result identifies Voynich's script, language, sounds, key, words or meaning.
No broad language/cipher-family exclusion follows. The one frozen diagnostic
is closed; no rule, threshold, conversion or local edit-mask rescue is proposed.
A separately registered inverse lexical control can now ask how many different
word sequences remain possible when the supplied sequence is removed.
