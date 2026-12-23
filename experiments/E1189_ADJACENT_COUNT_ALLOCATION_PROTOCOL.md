# E1189 — Are word-count fluctuations local to adjacent lines?

Cycle 24 block 4. Registered before implementation and new source access.

## Decision

E1128 selected a word-count budget over a glyph-count budget. E1129, E1160 and
E1161 support a shared leaf-level rate over their fixed simpler rivals. E1171
found no robust mismatch in the amount of within-leaf variation, but its
dispersion diagnostic is invariant to line order. Test whether nearby lines
share count fluctuations beyond what an exchangeable leaf-rate law explains.
E1153 tested glyph carry and charged the same count law on both sides. E1134
tested exact word alignment and stopped at support. Neither scored count order.
Select this count-allocation comparison. Reject another stopping-offset variant
and defer physical width because the necessary independent width observations
are unavailable. No claim of novelty outside the checked project records.

## Frozen evidence and prediction

Use only the E1134 ZL and IT TRAIN frames, SHA256
`18de378871ad74f9f274e68d223a9b99cce06d2fe992a2aabb804382dfd8f648` and
`d1c9b1837828eb030435210365b3f1c790ab2189ef52db27fa312a7039eabce9`, one
producer and one auditor pass each. Exact SHA history lookups missed the bounded
index. Manual review establishes E1134 and E1153 roles, link provenance and
closed passes. Project identity, token index and admitted edge fields only.
Decompression decodes the original packets, but no spelling fields are used.
Validate TRAIN group/page/fold, contiguous token indices, count 3..64 and
conservative one-to-one same-page numeric consecutive links. No bridge across
excluded links or missing lines. No images, raw, protected, or external input.

Partition each directed line chain starting at its root into disjoint ordered
quartets, taking the first four then the next four until a remainder under four.
Retain all line identities, unscored remainders and empty groups. Score only
quartets, conditional on the quartet sum S of excess counts `x_i = K_i - 3`.
All three models condition on the same `S` and the original cap `x_i <= 61`.

1. SHARED is the E1129/E1171 conditional law: independent Poisson draws given
   a shared leaf rate. Its quartet weights are proportional to
   `multinomial(S; x1,x2,x3,x4)`.
2. ADJACENT instead draws one Gamma(shape 2, common rate) for lines (1,2) and
   another for (3,4). Given S, the Gamma rate cancels. For pair totals u,v,
   weights are proportional to `multinomial(S; x1,x2,x3,x4) * (u+1)! * (v+1)!`.
3. CROSSED is the same two-rate model with pairs (1,3) and (2,4). It has the same
   parameter count, cap, total and per-slot marginal distributions as ADJACENT.

Normalize exactly over capped allocations. Check the normalized integer weights
by separating the total between pairs and splitting each pair's count into two
truncated binomial cells, independently from direct factorial weights. A
four-cell total above the cap needs its own normalizer. No fitted parameters,
test on a rotated partition, count or score inspection before freezing. Only
allocation is predicted. The quartet total and admissible geometry are supplied.

Gate each witness at 60 quartets with positive S and 15 groups with at least one
such quartet. Otherwise keep only readiness. If both pass, score all quartets,
including S=0, as bits per scored line, then average over physical groups with
scored lines. Use 2,000 paired group bootstrap draws, seeds `1189000 + view_index`.
Pass requires ADJACENT minus both SHARED and CROSSED to exceed .05 bits per line
with lower bound above zero in each witness. Preserve all signed results and
diagnose CROSSED minus SHARED without changing the gate. Audit quartets by
predecessor rank rather than forward chaining. Qualify normalization with exact
small-support enumeration, label permutation, zero-total and geometry fixtures.

A pass would distinguish adjacent from crossed fluctuation under the fixed
pair-rate law. Layout, selection and scribal context remain alternatives. A
miss deprioritizes this pairing law, without accepting order exchangeability.
The count-only result cannot identify language or semantics. Forecast under one
minute and 16 MiB. Cap each phase at 600 s and 128 MiB. Preserve partials, close
consumed and retired passes, and do not tune the pairing, rates or margin.
