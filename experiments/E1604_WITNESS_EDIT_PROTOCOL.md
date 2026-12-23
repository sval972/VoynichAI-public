_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1604 — Predict complete transcription alternatives at one edit

Compare a context-free edit law, a productive neighbor-context law and
an exact source-word lookup for different Voynich spellings at the same
universally aligned word spans. Strong context transfer to unseen source
words would favor a shared edit channel. Lookup can favor familiar
words while refusing a claim of productive transfer. These are models of
how the two modern recordings relate. The target is a recorded spelling,
with no claim of historical or paleographic correctness.

## Frozen exact sources

Use each phase's complete E1603 archived alignment result and the exact
E008 derived TRAIN conversion once per phase. Verify original row
identities, fold, word position counts, per-reading source and tail
fingerprints. E1603's producer and auditor archives have separate hashes
and UNKNOWN_IN_INDEX_COVERAGE history receipts. Their completed audit,
E1603 closure and earlier E008/E1588 records reconcile the actual histories.
data, external source or previously closed pass.

Keep every universally corresponding word. Count unchanged, multiple edit
and out-of-declared-alphabet positions as distinct coverage dispositions.
Score only words that differ by exactly one literal insertion, deletion
or substitution and both use the fixed ASCII lowercase alphabet.
Compare both directions with the same source groups. Every forecast gets
its source spelling and the fact that there is one edit, without the
true target spelling, length, operation, edited letter or edit position.
Enumerate all nonempty one-edit output strings, without using a query
vocabulary. Sum route probabilities when several edits produce the same
output. Training splits all original physical groups by the fixed folds.

## Three equal-support laws

For each observed training pair share its event count equally among all
compatible one-edit routes. Define route families by operation, old sign
when present, and FIRST/BODY/LAST/ONLY edit site. GLOBAL first allocates
mass to feasible families in proportion to their other-fold frequency
plus one half, then uniformly over their feasible sites. The new sign
distribution within that family has a half count per option. Deletions
have one option. LOCAL shares the exact same family and site allocation.
It changes only the new-sign distribution by conditioning on adjacent
source letters, smoothing with eight prior events drawn from GLOBAL.
WORD mixes the recorded other-fold alternatives for exactly that source
word with eight GLOBAL pseudo-events. WORD equals GLOBAL for a source
word absent from the off-fold changed-pair table. Keep complete exact
fractional normalization and no fit-strength search. Supply no
transcription correctness or assumed writer to any law.

## Evaluation and cap

Both directions require at least 60 one-edit events from 12 groups and
30 unseen-source events from 10 groups. Unseen means absent as a source
of any admitted change in the other-fold table. On nonpass report
support and coverage without probability effects. Otherwise evaluate
all admitted events and the separate unseen-source subset. Use correct
alternative log2 probability, equal-group differences and 2,000 fixed
group draws. Seeds are 1604000 plus ten times direction index plus
stratum index (ALL, NOVEL, FAMILIAR).

PRODUCTIVE requires LOCAL over both rivals on ALL and over GLOBAL on
NOVEL in both directions, each mean greater than .03 bits and lower
endpoint greater than 1e-10. WORD_LOOKUP requires WORD over both rivals
on ALL by the same rule in both directions, and NOVEL LOCAL-GLOBAL upper
at most .03 in both. Else unresolved. No one-direction rescue or claims
about multi-edit alternatives, overall transcription accuracy, the
manuscript's mechanism, language or meaning.

Qualify actual compressed JSON and JSON Lines paths, exact route
aggregation, multiple-route deletions, unchanged posterior totals,
fold exclusion, absent-word backoff, gate refusal, and complete audit.
Use 180 s, 512 MiB, 16 MiB result and 4 MiB progress per phase.
Expected under a minute per phase. Preserve all original failures,
retire unused passes and never rerun a native pass.
