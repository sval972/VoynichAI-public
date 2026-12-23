_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1443 — Can internal spelling distinguish a label from prose?

Cycle 74 block 4. Select a role-specific spelling law versus
a shared one. E368 inventoried exact recurrence between
record types. E369 found that the leading form did not have a
verified object role. E1442 tested a different line-opening
prediction and stays closed. This study uses recorded format
roles as targets, without proposing names or reopening images.

Use only the separate ZL and IT E368 TRAIN incidence graphs
with their audited checksums. Validate witness, role, locus,
physical-group split and side metadata. Select complete
one-token LABEL records in L0/L1/Lz and the first token of
qualified P0/P1 PROSE records. Retain original spelling.
Eligibility requires at least three ASCII letters, with
uppercase retained as distinct. Keep eligibility tallies and
reject unmatched, unqualified and other roles. Make disjoint
label/prose pairs within the same folio side, exact literal
length and first and last signs. Select each role by SHA256
rank of witness, locus and original token index, then the
original identity. Match to the smaller count. No score enters
matching and no incidence is reused.

Fit only on paired examples from other physical-group folds.
For each interior sign, use its previous literal sign and
its zero-based offset capped at three. Smooth shared global
counts with half counts over the fixed 52 ASCII letters.
Shrink pooled context to global with eight pseudo-observations,
then shrink each role's context to the same pooled law with
eight pseudo-observations. Multiply interior-sign probabilities
to score each role assignment. The last sign is held fixed by
pairing. Normalize the two assignments, label/prose and
prose/label, to one choice probability. A shared role law gives
one half regardless of each word's individual probability.
This is a paired assignment test, not a word generator.

Require >=40 pairs across >=8 physical groups and >=25
nonidentical word pairs across >=6 groups per witness. Score
all matched pairs. Use role-law minus shared in equal-group
bits per pair, 2,000 paired group resamples, seeds 1443000 and
1443001 and E1416 near-zero rule. ROLE_GAIN requires both means
negative rule. SMALL_GAP requires intervals inside [−.02,.02]
in both. Otherwise UNRESOLVED. Failed support means
UNASSESSABLE_SUPPORT and preserve any passing witness summary.
Record all retained identities, support and choice counts.

A role gain would constrain what transfers between short
label records and running text within the tested population.
Lexical selection, editorial role labels and transcription
practices remain alternatives to a different spelling system.
The study supplies no object association, name, or language.

One new producer and one auditor pass per exact E368
witness graph, two files per phase, no PAIR graph, source
ledger, original text, images, annotations, protected or
external access. Prior E366/E368 exposure and exact scopes
retained. Alternate rank selection, fold subtraction, rational
odds and independent resampling. Owned checks for schema,
no incidence reuse, side and endpoint isolation, and assignment
normalization. 90 seconds per phase, 8 MiB per archive.
Preserve original failures and retire unused passes.
