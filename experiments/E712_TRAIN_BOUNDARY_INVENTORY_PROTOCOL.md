# E712 — TRAIN boundary counts conditional on complete-word inventory

Prospective registration on 16 October 2026. User resumes to roughly 1%
allowance remaining; the previous 30% stopping instruction is superseded.
Preserve all completed controls and original reports. No decoding claim.

## Scope and source admission

Read only the already-exposed TRAIN records in results/E030/v1/records.jsonl.gz.
Use the strict-v1 views ZL and IT independently, with two fixed cohorts each:
their complete strict eligible set (native) and E030's frozen witness_matched
locus memberships. Do not choose a new intersection or edit a word. There are
eight analysis configurations: two witnesses x two cohorts x EVA/STA.
Matched witnesses share locus membership, not necessarily words or units.
Native coverage differs; do not treat differences as replication error rates.

Freeze records, memberships, folio split, original E030 validation, existing
unit-map implementation and two raw mapping files before analysis. Assert
each selected locus's split/group/page, membership uniqueness, >=3 words,
token/unit/span alignment, exact existing STA decode and canonical re-encode.
EVA means literal token codepoints; STA means the frozen per-word code lists,
not splitting serialized two-character codes. No uncertainty repair, witness
merge, raw-corpus reparse, held-out text or new source/image/network admission.
Preserve coverage/exclusion policy inherited from E030 explicitly.

## Fixed questions and predictions

P1: qualify the new source adapter with at least 12 source-free scientific
fixtures before native execution. Boundary classes use every selected word's
initial and final unit counts: START if initial_count > 2*final_count; END if
final_count > 2*initial_count; otherwise NEUTRAL, including exact equality and
zero/zero. Classes are fitted independently per configuration on TRAIN only.
They are invariant under either permutation reference. This deliberately
declared diagnostic is not an adoption/replication of the external pipeline.

P2: for each complete line define each word category as
2*int(final_class==END)+int(initial_class==START). Observe T=sum a_left*b_right.
Use E711's qualified exact rational moments under FREE whole-word order and
FIXED_EDGE order (interior word occurrences permuted, endpoint words fixed).
Handle physical 0/1-word lines as T=0 in the reusable adapter, though admitted
native records all have >=3. Two-word lines have deterministic fixed-edge T.
Retain all line scores, category sequences, moments, provenance pointers and
folio summaries. Do not concatenate lines, omit interior words, or shuffle
symbol columns independently. Duplicate words are occurrences under reference.

P3: sum independent per-line reference means and variances within each cohort
and folio. Report actual counts, boundary denominator, observed/reference rates,
signed excess, exact moments, and both one-sided Cantelli reference bounds at
the observed score. Bound 1 when the observed count lies in the opposite tail
or at the mean; retain zero-variance cases exactly. These are conditional
reference bounds, not calibrated population p-values or language probabilities.
No sign/magnitude is predicted; the result diagnoses this newly specified
reference, not a new discovery that adjacent words are dependent (E010 exists).
No rank-selected pair/character, adaptive cutoff, multiple-testing claims,
Monte Carlo, test refit, or post-hoc exception exclusion.

P4: descriptive pooled boundary-count tables within each configuration also
get E709's four-term information decomposition, with START/END/NEUTRAL classes
for both endpoints. Retain full count tables and all terms. Total-minus-coarse
is not only within-fixed-class information. The decomposition is descriptive
finite TRAIN mutual information, not a shuffle-adjusted test or population
estimate. Compare exact observed source counts and independent entropy oracle
within fixed tolerance 1e-11 bits. No residual-based historical mechanism claim.

## Verification and decision

Freeze new adapter/tests/runner before execution; freeze independent audit
code separately after outputs, preserving production freezes. Independent
audit rebuilds selections/units/classes/categories/count matrices from original
frozen TRAIN rows without importing the new production adapter; check all
line moments using E711 ordered-event oracle (cache identical questions),
and decomposition via E709 entropy oracle. Exact rational checks have zero
tolerance. Verify every selected line and all eight configurations, not samples.
Any failure stops interpretation; preserve failed artifacts and use additive
versioned repairs only. Freeze output before audit, seal only after guard logs
close. Record source exposure as existing TRAIN reuse, with protected sets closed.

CPU expected under 2 minutes per phase; cap 600 seconds and 128 MiB outputs,
checkpoint one configuration at a time. No long machine-bound run expected;
notify before any extension. STOP all research on physical Disk154/NTFS140.
No GPU/Azure/install/reset/contact/publication. Every report includes plain
language. Commit locally. Fixed grid closes on completion: a follow-up requires
a distinct mechanism question and registration, not significance rescue.

If excess is small, inventory explains this particular statistic under this
reference; this does not prove random text. If excess persists, ordering/line
structure deserves a specific mechanism test; this does not prove natural
language. Either result leaves semantic anchors and historical writing-unit
identity unresolved. No language or cipher family is established.
