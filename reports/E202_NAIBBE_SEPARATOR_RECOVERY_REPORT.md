# E202 — Naibbe recovery after one ciphertext separator is removed

2026-10-04. Adaptive fixed known-key controls; no manuscript or language-corpus input.

## Result

All three registered all-case recovery predicates fail. Isolated canonical v2 token recovery remains qualified by E201; one removed ciphertext separator changes that guarantee. The published BASIC/compound decoder often cannot find a reading and sometimes gives only a wrong stream. A complete inverse over one or two qualified tokens always retains the true stream, but can retain other streams too. These are separate implementation and mechanism limitations.

The fixed dictionary contains all138 canonical unigram code choices plus one lexicographically selected v2-safe representation for each529 ordered plaintext pair. All667 isolated controls decode exactly. Every ordered fixture pair was joined, producing444,889 cases. The inverse uses the full E201 qualified dictionary, including all18,711 safe bigram choices; it is not restricted to the selected fixture subset.

| Pair kind | Cases | Published unknown | Published wrong only | Published unique correct | Published ambiguous with truth | Inverse unique correct | Inverse ambiguous with truth | Both fragments in source CSV |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| UU | 19044 | 0 | 321 | 18716 | 7 | 14140 | 4904 | 19044 |
| UB | 73002 | 72100 | 386 | 515 | 1 | 60041 | 12961 | 552 |
| BU | 73002 | 72291 | 213 | 498 | 0 | 58540 | 14462 | 552 |
| BB | 279841 | 279767 | 67 | 7 | 0 | 247244 | 32597 | 16 |
| TOTAL | 444889 | 424158 | 987 | 19736 | 8 | 379965 | 64924 | 20164 |

U means a one-letter token, B a two-letter token. These counts weight the fixed code-choice fixtures, not the encoder's natural text, shuffled deck or3% space-removal distribution. The large BB group dominates the pooled count; the table is not an estimated real-message error rate. Every row and the first20 case-index examples for each failure category are retained.

The first case is concrete: two `ol` tokens each encode `a`. Removing their separator produces `olol`, which also has a qualified ordinary-token reading `ee`. The supplied decoder takes the ordinary reading and returns `ee`, losing the known `aa` answer. A decoder that keeps both alternatives avoids that forced choice, but cannot make the ciphertext uniquely identify which original stream was intended. Constructive execution of the original encoder and reachability assumptions require a separately registered next check.

The source compound branch tests fragments against its CSV glyph-type set, whereas most complete safe bigram glyph strings are concatenations absent from that set. This explains a concrete candidate restriction; it is not an outcome-selected fix. The registered source code remains unchanged. No parser, threshold or table was revised to improve these results.

| Registered predicate | Result |
|---|---|
| published_contains_truth_all | FAIL |
| published_unique_truth_all | FAIL |
| qualified_inverse_unique_truth_all | FAIL |

Joint recovery: **FAIL**. Correctness gates pass: all667 isolated controls exact, and all444,889 true streams occur in the complete two-token inverse. Original spelling/word boundaries were already removed before encryption. Our one-join study does not quantify multiple consecutive removals or prove the exact settings used for a published Latin/Italian dataset. It does not refute every language-assisted decoding method or the historical ciphertext hypothesis.

## Independent verification and preservation

Forty-two source-free scientific fixtures pass. The verifier independently reconstructs fixture selection, uses a character-trie inverse, a stack/algebra expression parser, and a separate implementation of the supplied decoder's branch policy. Every444,889 record, rendered output, plaintext set, counter, predicate and first-example list matches exactly. This goes beyond reexecuting the shared original function bodies, though the original code/row adapter remains explicitly shared. All source hashes and previous seals check. Compressed complete rows occupy7,304,631bytes; primary worker29.93seconds and independent audit39.14seconds, below conservative notice/caps. Both storage guards completed with no new events.

Michael A. Greshko(2025), DOI10.1080/01611194.2025.2566408, remains credited; raw source and citation/license terms are retained. No new manuscript/language text, CAL/FINAL, GPU/Azure resources, reset, publication or researcher contact entered this experiment. E198 reader replay continues separately.

## Plain-language explanation

**Question.** Does the artificial cipher stay readable when its program joins two ciphertext tokens by removing a space?

**Approach.** We joined every pair from a fixed collection of valid tokens. We compared the author's decoder with a check that keeps every legal way to split the result, rather than guess one answer.

**Findings.** Individual valid tokens decode correctly, but joining them can hide the intended reading or create multiple answers. In one small example the same joined text can represent `aa` or `ee`. Keeping alternatives prevents a forced wrong answer; it does not tell us which answer is right.

**Limits.** This is a controlled artificial-cipher study with a known key. Its case counts are not real-message error probabilities, and it does not translate Voynich or show which historical system was used. Natural-language context might resolve some ambiguities, but that needs its own test.

**Next step.** Verify selected collision cases through the actual encoder, then define any complete-message or manuscript comparison with explicit segmentation uncertainty and refusal rules. Preserve the successful isolated-token result and the joined-token failures together.

[Protocol](../experiments/E202_naibbe_join_protocol_v1.md), complete summary, all joined cases, [independent audit](../results/E202/v1/validation.json), [ordinary-token controls](E201_NAIBBE_TABLE_DECODER_REPORT.md).
