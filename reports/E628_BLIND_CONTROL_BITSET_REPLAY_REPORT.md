# E628: same control answers with optimized row detection

## Plain-language explanation

**Question.** Does the qualified row-mask optimization solve the four controls
that the previous search could not finish?

**Approach.** Replay all16controls on exactly the same complete tables and
15-second/node/state limits. Search inputs omit old answers and teacher keys.
The only algorithm change is the already qualified fully-bound-row check.

**Finding.** Results remain12possible/4unresolved. All twelve completed positive
witnesses are identical to the previous run. Ten full formal-unambiguous
extensions are retained. No additional control is solved.

**Limits.** The replay body is shorter in this run, but concurrent CPU work
was uncontrolled; this is not a calibrated speedup measurement. Four known
answers still exceed the search budget. No manuscript or language result follows.

**Next.** Test the same qualified implementation on the exact native tables,
then move to additional unchanged-ranked TRAIN constraints. Preserve the four
unresolved controls as a continuing algorithmic limitation.

## Audit and preservation

All16table-only inputs are reconstructed byte-for-literal from their bound
source tables, retaining row order, original models and identities. Every
positive is checked against18original observation groups, dictionary, injection,
alphabet, code bound, chosen rows and unrestricted completion count. Formal
construction uses both independent code procedures and a checked full extension.
Fresh and combined counts remain ordinary12P/4U, formal10P/6U. There are no
new positives or lost old positives. Nineteen fixtures/all five audit gates pass.

Replay body 73.200678s; audit 7.268668s. Detailed node/time
comparisons are descriptive only. Every terminal storage guard is clean.
No native search, model/vocabulary/code-bound change, protected/image exposure,
GPU, Azure, publication or contact. A selected ambiguous key never excludes
the formal family; unrestricted completion counts are not UD counts.

Sources: [protocol](../experiments/E628_BLIND_CONTROL_BITSET_REPLAY_PROTOCOL.md),
audit,
descriptive comparisons.
