# E074 - Distinct-bag weighting on fixed candidate keys, v1

Frozen2026-09-24 before computing alternate scores. Adaptive diagnostic motivated by E073 repeated-form concentration. No search, new source interval, native data or global optimum claim.

## Definition and predictions

Occurrence score is the sum of frequencies of encrypted bags that decode to a fitting-dictionary bag. Type score instead gives each distinct encrypted bag weight one. Distinctness is defined on unordered symbol-count bags, not ordered words; anagram-equivalent word types share one bag. Since mappings are bijective, bag equality is preserved by every tested key. No fitting frequency, normalization, smoothing or threshold changes.

Predict that type weighting reduces the repeated-form contribution to E072 Hebrew's wrong-key advantage. Whether it restores the true key as a strict local maximum is untested. It may create ties or worsen other views. All outcomes are retained; this is not an acceptance gate for native use or a language selector.

## Fixed comparisons

All four PRIMARY views, all E071/E072 final search keys (four per budget), and the true key as reference. Keep duplicate candidate keys as separately labeled runs, and report unique key count. Candidate selection uses estimation type hits only; ties prefer smaller budget then lower start. True key is excluded from candidate selection unless a search independently produced it. Evaluate chosen candidates descriptively on both already exposed evaluation intervals; no prospective confirmation claim.

Enumerate the same1,595 true-key single swaps as E073, scoring both occurrence and type hits at all three stages. Record type support and true scores, better/tied/worse counts, maximum differences and changed candidate rankings. Type-score and occurrence-score ties remain separate. Do not increase the candidate set, adjust capping, use square-root/log weights or run optimization after seeing results without a new registration.

## Verification and budget

CPU target under3minutes, storage<20MB, no GPU/Azure. Compare alternate-score production sorted-string bags against independent count-vector membership; occurrence scores must reproduce E073 neighbors and E071/E072 relevant records exactly. Tests check repeat invariance, anagram collapse, permutation preservation and weighted/type disagreement. Verify source hashes, full candidate mappings, selection rule, both-stage outcomes and all prior seals. Every report includes plain-language explanation. Future search settings and new evaluation interval require a new frozen design.
