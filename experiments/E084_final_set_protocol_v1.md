_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E084 — Conditional native final-set feasibility, v1

Frozen 2026-09-27 before new native subset enumeration. Extends E075's necessary count constraint to existing training representations, with a separate inventory-capacity assumption. This is an adaptive training-data diagnostic, not independent confirmation or language detection. E083 left historical glyph fidelity unresolved.

## Exact assumption contract

A source has 22 ordinary and five distinct final symbols. Every source word contains at most one occurrence from the five-symbol final set. Final shapes are realized before scrambling; a fixed injective substitution and arbitrary within-word permutation preserve symbol multiplicities and word boundaries. There is no noise, homophony, merging of final/base letters, symbol insertion/deletion, digraph reassignment, alternative segmentation or post-scramble re-realization of endings. Treat this as a specified mechanism, not a universal historical Hebrew orthography claim.

Two endpoints are required. OBSERVED_FIVE demands all five distinct final symbols actually appear. MISSING_ALLOWED permits some of the five to be absent, retaining the full 22+5 source capacity. For N observed native symbols, an injection is possible only if N<=27. At least r=max(0,N-22) observed symbols must be final. They must form a set whose total occurrence count in every word is at most one. An observed symbol repeating in any word is ineligible; two eligible symbols that co-occur in any word conflict. Let alpha be the largest independent set of this graph on eligible symbols. The abstract count/capacity model is feasible iff N<=27 and alpha>=r. This is sufficiency only for the abstract allocation/count constraints, not for Hebrew words, correct original placement, sounds, grammar or meaning. OBSERVED_FIVE additionally requires N>=5, N<=27 and alpha>=5. Also report pure five-set feasibility without 27-symbol capacity, so these causes are not conflated.

Proof: choose r eligible mutually noncooccurring symbols as finals, assign the other N-r observed symbols to ordinary identities, and leave unused identities absent. Conversely any legal injection partitions observed symbols this way. Unknown original within-word order can put the sole final at the end. That construction says nothing about whether a resulting string is a real word. When N<=22, the missing-allowed constraint is vacuous: assign all observed symbols to ordinary letters. This explicit identifiability limit must be reported.

## Frozen data and outputs

Reuse all32 E030 configurations, exactly as stored memberships: separate ZL/IT witnesses, strict/uncertain-split/uncertain-join policies, native/witness-matched/spacing-matched cohorts as already defined, EVA codepoints and canonical STA units. Primary presentation: strict witness-matched four panels; remaining panels are registered sensitivity views, not independent replications. Training-only source records, no new exposure or exclusions. E030 records/memberships and conversion maps are pinned; assert physical-group split and mapping roundtrip before using a record. Do not read main validation/test text.

For every configuration preserve N, token/type/locus/physical-group denominators, alphabet support, repetition-exclusion witnesses, every conflict edge and its first deterministic token witness, all feasible five-sets, exact alpha, one lexicographically smallest maximum set and count of maximum sets. Support for every five-set is occurrence count, distinct words and physical groups per member. Token witnesses retain source/view/locus/token-index/literal/units so certificates remain inspectable. No frequency cutoff, graph pruning that changes feasibility, selected-page removal, p-value or tuned threshold.

Enumerate all independent sets using deterministic increasing-index recursion. Cap2million visited states per configuration and100MB total outputs; if exceeded preserve partial/error logs and make no feasibility/completeness claim. An independent verifier must use exhaustive combinations of eligible symbols, independently reconstruct graph/first witnesses directly from the E030 records, and check every five-set and maximum certificate. Repeated panels may share computation only if their exact inputs match and provenance stays separate.

Known controls: retain E075's frozen four-language five-set results as scope context, not new calibration. Before native execution test constructed positive/negative examples, repeated symbol exclusion, pair conflict, absent-final capacity, N>27 rejection, N<=22 vacuity, bijective relabeling, within-word permutation and independent exhaustive small-alphabet truth. No dictionary, optimizer, native language ranking, terminal-position frequency or historical-source comparison.

## Decisions and resources

If observed-five fails but missing-allowed passes, do not reject the permissive model. If both fail, name the exact representation, capacity and/or count contradiction. If some panels differ, preserve that dependence rather than pick a favored alphabet. Feasible sets are structural compatibility only. Main holdouts remain closed, and any noisy/partial extension requires a new registration.

