# Prospective E328/E329: representation effects under a shared proper backoff model

Unregistered and unexecuted; no native scores inspected for this new model.
E327 missing-source controls remain the current experiment. This proposed return
to manuscript evidence follows the current roadmap and does not reopen the
closed historical sample/rate/inventory/restart grid or RAW context-order grid.

## Motivation and discriminating question

E263's fixed f/p abbreviation proposal loses to simpler allograph alternatives.
E264 shows that increasing RAW memory with additive1/10 smoothing does not
explain the small allograph gains; it explicitly leaves sparse-context smoothing
as a possible cause, not an identified explanation. E006's good baseline uses
hierarchical backoff but supplies token lengths. A fair next specificity question
is whether the same proper length-generating backoff model changes those small
representation gains, applying it symmetrically to every fixed candidate.

Keep all five E263 representations (RAW, ABBREV_A, ABBREV_B, ALLOGRAPH_A,
ALLOGRAPH_B), original source alphabets, roles, mapping and normalized spelling
channels. Replace only each candidate's order2canonical conditional table with
an exact hierarchy: role-unigram with alpha1/10, role-last-character shrunk to
that unigram with strength20, role-last-two-characters shrunk to the preceding
tier with strength20. Constants are inherited design choices, not optimized
on current native targets. Explicit EOS generates canonical length. Charge all
surface spelling choices exactly as in E263. This is controlled regularization,
not a capacity-equivalence theorem or an independently identified historical map.

## First E328, artificial qualification only

New code must preserve earlier modules unchanged. Qualify every conditional row,
proper EOS lower bound, exact canonical/surface factorization, spelling-channel
mass and deterministic preimage. Tiny alphabet a,e,f,k,p,t permits all mappings.
Fixed existing six-token toy: fa/FIRST,tea/FIRST,pa/OTHER,kea/OTHER,ff/OTHER,
kte/FIRST. Exhaust canonical complete words through length3 and surviving
length4 prefixes:1,198word/model/role cases and4,640prefix cases across five
models/two roles. Complete word mass plus surviving prefix mass must equal1;
surface variants sum1 per canonical word, including empty/unseen contexts.
Freeze independent direct Counter/sequence oracle and invalid-input fixtures,
source hashes, predictions and resource caps before any qualification output.

## Then separate E329, native TRAIN development

Only after E328 qualifies, freeze the native question. Reuse original E263
selected/reference/exclusion/fold provenance, then apply any later documentary
exclusion union from LR021/022/023 and f85_f86 identically to all candidates.
Do not silently call an old subset eligible without verifying the newer union.
Preserve an explicit selected/excluded ledger and all original witness rows.
Keep original five TRAIN folds and FIRST/OTHER roles, both strict witnesses,
fit on other TRAIN folios only. Do not reuse scores fitted on now-excluded groups
as if they were matched current baselines; if the union changes membership,
recompute every required baseline on the same new population and label that
post-outcome exposure adjustment. No native VAL/FINAL/CAL, merged witness or
silent tokenization/canonical corpus change.

Predeclare all token-weighted and equal-folio comparisons, conditional-context
support and exact word probabilities. A sensible primary specificity prediction
is that shared backoff reduces each allograph's gain over matched RAW in both
witnesses; test actual original-surface probabilities rather than normalized
canonical strings alone. Report every sign/reversal and negative result. Do not
choose smoothing, mappings, roles or weighting after outcomes. This tests a
specific explanation for a small prediction gain, not reading accuracy.

After this bounded comparison, require historical/physical or independent
semantic evidence for any representation proposal. Existing Hebrew/juniper,
terminal-form and source-recognition limits remain. No sound assignment,
dictionary crib, paper novelty, new-source claim or manuscript family adoption.
CPU first, guarded/checkpointed, preregister numerical/resource caps, independent
audits, plain-language reports, seals and local commits. No Azure requirement.

## Plain-language explanation

**Question.** Do the small benefits from treating two symbols as letter variants
come from a real writing clue, or from how sparse examples are handled?

**Approach.** Give every competing explanation the same method for falling back
to simpler patterns when examples are scarce, while still predicting the exact
original spelling and its length.

**Findings.** None yet. Earlier results make this a useful limited test, without
establishing which explanation is historically correct.

**Limitations.** Improved prediction cannot identify sounds or meanings. The
training folios are reused development data, and handwriting remains uncertain.

**Next step.** Qualify the new probability calculation on artificial examples,
then register a matched TRAIN-only comparison with current exposure exclusions.
