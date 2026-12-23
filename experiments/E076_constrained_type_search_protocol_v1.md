_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E076 - Type-weighted and final-set constrained search, v1

Frozen2026-09-24 before implementation runs or new evaluation selection. Adaptive known-language development following E074/E075. No native corpus, language ranking, cipher-family identification or historical orthography claim.

## Arms and fixed inputs

U: unconstrained distinct-bag search for AR_LETTERS, EN_LETTERS, HE_FINAL, LA_EXPANDED, four starts each. C: Hebrew only, four branches corresponding to all four E075 estimation-feasible cipher sets in their saved ascending order, four starts each. Each C branch maps its five cipher symbols exactly to the five known HE_FINAL plaintext forms, and the complement to the complement. Do not select the true final set from E075 evaluation outcomes. Total32 starts,1.6million proposals. C has four times U's Hebrew candidate budget; no equal-compute superiority claim.

Use exact E071 estimation bags, alphabet, fitting word counts and truth permutations. Set each distinct cipher bag weight to1, with no occurrence reweighting elsewhere in the objective. Keep50,000 proposals, temperature20 to0.2 over the full run,25 greedy steps. Numeric temperatures are unchanged although objective units change; this is a fixed schedule under a different objective, not a tuned temperature comparison. No further schedule/weight variants inside this experiment.

## Explicit initialization and proposals


Extend the strict request schema with initial_keys (four explicit valid permutations) and partition (null for U, otherwise cipher/plain index lists). Validate every initial key against its partition. Swap proposals use the original RNG seed68000+10*view_index+start, repeatedly drawing the original sorted two-position sample until it is an allowed within-group or within-complement pair. U accepts every drawn pair and therefore preserves the original proposal procedure. Greedy scans only allowed pairs in lexicographic order. The objective's integer-radix arithmetic remains unchanged. Reusing seeds across C branches creates dependence; no independent-replicate confidence claim.

Tests must show complete unpartitioned5000-step equivalence to the old core when given identical weights/initial keys, valid constrained proposals, partition preservation, exact incremental scoring and invalid request rejection. Corpus requests always use50000 steps. Preserve all original source versions.

## Selection and prospective evaluation

Choose each U view's best type score, ties lower start. Choose C across all16 outcomes by type score, ties lower branch then lower start. Keep U and C as separate arms; do not choose between them using evaluation. Save selected keys, request/output hashes and timestamps before opening NUM/DEU eligible positions6000:7000 in each view (2000 words/view). Abort on insufficient support or out-of-alphabet symbols without replacement or normalization. Check disjointness from earlier selected evaluation intervals.

Evaluate every new start and the four E072 occurrence-selected keys on this common interval. Report raw occurrence and type hits separately, exact-word frequency decoding, oracle vocabulary coverage, symbol/character-weighted key accuracy and implied Hebrew final-set validity. Label primary selected outcomes and all-start sensitivity. The source language and script inventory are supplied in these controls; applying the result to Voynich requires separate readiness gates.

## Operations and verification

