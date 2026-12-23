# E081 - Dictionary scores cannot detect destroyed word order

Completed2026-09-24. Exact structural certificate on existing known-language estimation controls; no native data or optimization rerun.

## Plain-language explanation

We shuffled the order of the3,000 words in each artificial cipher nine times. Almost every word moved, and almost every original neighboring pair of individual tokens disappeared. Yet the letter solver received exactly the same mathematical request every time, because its score only counts each word's letters and repetitions, not the order of words.

This means no threshold on that score can accept the original passage and reject its shuffled version because of word order. A high dictionary score therefore cannot establish that the output is a coherent text. The context experiment can detect some order information, but that is a separate measurement.

The next test changes the contents of the words as well: it will redistribute letters across the same word lengths, then give the solver the same search budget. This checks how many plausible dictionary matches optimization can create in a more severely disrupted input. It will not prove rejection of every kind of meaningless text.

## Exact invariance

The [protocol](../experiments/E081_order_collision_protocol_v1.md) uses nine registered random permutations per view. Each whole token record travels with its ID. Word-length order changes but the multiset of words, every letter total, and every bag multiplicity are unchanged. Occurrence-based frequency starts reconstruct exactly. Converting those bags to unit weights reconstructs each frozen E076 U logical request byte-for-byte in canonical JSON, including settings and all four initial keys.

The verified search core is deterministic given that request and start index. Identical complete requests imply identical search traces and selected outputs. No optimizer rerun is necessary to establish this collision. All36 requests match their reference hashes; occurrence/type hit totals and token-identity frequency predictions also match exactly.

## How much order changed

Each sequence contains3,000 tokens and2,999 directed adjacent positions. Ranges below cover nine permutations. Identity edges compare specific token IDs; word-value edges also count accidental matches between repeated ciphertext spellings.

| View | Tokens moved | Original directed identity edges retained | Original directed word-value edges retained |
|---|---:|---:|---:|
| AR_LETTERS | 2997-3000 | 1-2 | 103-132 |
| EN_LETTERS | 2998-3000 | 1-3 | 414-463 |
| HE_FINAL | 2998-3000 | 0-3 | 113-140 |
| LA_EXPANDED | 2998-3000 | 0-2 | 148-175 |

Certificates, all saved permutations and all108,000 prediction rows preserve exact evidence. Repeated word values explain why more value edges survive than identity edges; the two quantities must not be conflated.

## Interpretation and limit

Observation: the input sequences have extensively changed adjacency while all optimizer inputs and outputs remain identical. Deduction: order-blind dictionary scores cannot discriminate this pair of inputs on order grounds. This is a property of the representation, not a newly discovered defect unique to our implementation.

The controls are order-disrupted, not proven meaningless under every possible interpretation. Some local fragments or lists may survive. The certificate does not show that no other statistic can distinguish them, nor does it refute an arbitrary-anagram model which still preserves word order. No manuscript language or cipher family is established.

[Next design](../experiments/E082_design_brief.md) changes bags by redistributing characters while preserving total character counts and word-length slots, with equal optimization budgets and separately seeded synthetic evaluation. No acceptance threshold is selected here.

## Verification

[Validation](../results/E081/v1/validation.json):4 tests;36 exact request certificates;144 reconstructed starts;108,000 permutation checks and independent count-vector predictions. All3,565 prior sealed hashes pass. No new source text, main native holdout, GPU or Azure use; no active process.
