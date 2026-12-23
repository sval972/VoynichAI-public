_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# E2388 r02. Can a previously fitted alphabet identify a passage and forecast three held letters?

This amendment addresses the r01 methods review under the original registration. No real seed, fitting lines, test passage or continuation has been drawn. The prefix-only development search abstained on 166 offers. Replaying the 166 exposed prefix decisions with the true alphabet gives 5/24 Genesis, 7/24 epic, 3/24 Psalm, 4/22 other-Psalm-witness, 1/24 absent Leviticus, 0/24 artificial and 0/24 wrong-carrier acceptances under the proposed three-letter check. The Leviticus hit had the wrong source. E2372's original fluency gate also admitted all six pseudo-Latin controls. Here the endpoint is new verse identification with independently readable continuation letters under a key fitted on separate lines.

## B1. What is searched

The only searched bytes are the 3,549 normalized units in catalog.jsonl, SHA-256 c5211a214f2745add6a3367901e67b272a8e85a399ecef5b14fbecf282d68786. The manifest commits each witness separately. Each LF-delimited record contains the work, witness, original address and list of folded words. The address is work/original-address; a location adds the witness and zero-based letter offset. Every match stays inside one editorial unit. Two BnF copies sharing the same Psalm verse share one passage but retain both locations and readings.

| Witness | Units | Letters |
|---|---:|---:|
| Genesis | 1,530 | 134,883 |
| Exodus | 1,211 | 110,915 |
| Aeneid I | 756 | 27,890 |
| BnF latin 774 | 26 | 1,556 |
| BnF latin 765 | 26 | 1,561 |

Leviticus and Douai 182 are excluded. The broader producer collection supplies eligible plaintext and prior exclusions; the reader API accepts just the hashed searched catalog. Replaying this file reproduced all 166 exposed locks, including witness ties. The same printed Genesis/Exodus edition supplies true queries and library partners. One cannot infer cross-edition accuracy from a pass.

## B4. Generation and opportunity

Each of two artificial manuscripts has one independent alphabet across 127 training lines and four classes of 24 test lines, 96 offers per manuscript. Genesis is processed first, including all fit and query selections, then Exodus. A distinct historical body is used at each fitting and genuine query location across both books, including wrong carriers. Candidate pools, previous addresses/bodies, chapter limits and minimum length 16 remain as registered. Use all eligible GEN/EXO chapters 1–16 for fits, chapter 17 onward for tests, absent text from LEV, same-book wrong carrier. Keep all catalog repetitions during search. Capacity before the old identical-body exclusions was 1,107 GEN, 710 EXO and 344 LEV eligible test addresses. Stop without redraw on insufficient support.

generator.py specifies every HMAC argument and all ranking domains. Messages are ASCII-escaped compact JSON arrays and a terminal LF; integers are unsigned big-endian. Within each pool, process verses in keyed rank order. The next eligible unused body must accommodate the entire next archived mask; assign the i-th accepted verse to the i-th mask. The longest training and test masks need only 11 and 10 positions. Choose offset by HMAC integer modulo the number of legal starts. Classes follow present, absent, wrong, artificial. The fixed synthetic starting letters ar are emitted, then the per-offer HMAC digest interpreted as a big-endian integer seeds Python Random; subsequent letters follow the unchanged E2372 smoothed trigram probabilities.

The historical source table contains six IV and six III columns here. core.py includes their exact folded second signs for all 23 eligible input rows. Column choice uses the per-position keyed integer modulo six. Every III output is one of a,e,o,s,u and passes through the same block permutation. All five belong to the IV alphabet. The fitted inventory can still lack a sign. Record missing prefix and continuation signs for each reader, and count wrong-carrier abstentions with this limitation separately. The true key has full coverage. The three IV exceptions allow f to yield s, k to yield b and y to yield i; all ordinary choices remain available.

The original mask file SHA-256 is 42e065be34c4cbb10612a5ac5d9bc98968a6d667bb5d66f96fa99b39949d8c24. The 127 training rows retain their stored order, lines and erasures. Before the earlier prefix search, 12 longest VAL intact runs were selected (ties by original geometry hash), then the first 12 remaining by that hash. The same 24 geometries recur in all classes and both blocks. Use the earliest longest intact run and reserve its final min(3, length) positions. No erasure or line boundary is crossed. The fixed reader operates on each opaque offer automatically without class, order, address, fit locations or mask identity. Manual inspection or adaptive answering of challenge rows is prohibited.

## B2 and B3. What constitutes a successful prediction

E2372 keyfit at 10d1ae9cd0 has SHA-256 7589d6bc31dfd4ea55e65a8f2976a58f66c5a7f251b0aecf2a305d27d970e32a. core.py uses the same search, starts, tie handling and fit scores, with its three immutable tables passed as an argument. Resource hashes pin their values. The reference is E2372's Virgil and Aquinas, each normalized before building its own contiguous grams by lowercase, decomposition, j/v/w folding, and filtering to the fixed alphabet. No new words enter these tables. Production uses Python 3.13.15 and NumPy 2.3.2. The producer ingredient builder and input hashes are listed in the packet. A fixed synthetic keyfit result was independently obtained with the archived E2372 function.

Both keyed readers use the identical offset search. The prefix-only reader enumerates all compatible partial injections, including every rendering of the three exceptions and every remaining possible value for a new sign. Prefix canonicalization caches only equivalent patterns and maps possible future readings back to the original handles. Every compatible location must have the same letter at a proposed continuation position; a missing position vetoes it. Empty or unmapped prefixes cause abstention. Lock the passage only if all offsets have one address. Attributions require a unique passage, three locked forecasts compatible with the held signs, and at least two distinct forecast letters independently decoded as singleton rows. Forecasting a complete word also requires agreed word boundaries and correct singleton readings at every position.

The safety denominator includes every class and overlap stratum. Any accepted wrong origin, wrong carrier, artificial source or wrong letter at a correct address violates zero-false. For each trial report separately whether the literal normalized entire intact prefix-plus-continuation occurs in Virgil, Aquinas, any complete fitting verse of its block, or at another witness/address/offset of the searched library. Search overlapping offsets and include parallel Psalm witnesses. Only the generating physical location itself is exempt. Empty stretches receive no overlap flag and cannot qualify as opportunities. These flags are used only after declarations. A clean evaluable opportunity is a present clean address with a nonempty prefix and three held slots, regardless of the decoding success.

Each block needs at least two clean evaluable opportunities. Fewer means insufficient support and no advancement. Otherwise require at least two correct clean fitted attributions, strictly more than the prefix-only reader, and zero false fitted attributions. Both blocks must pass. Report the true-key positive ceiling, same-trial false calls shared by oracle and fit, errors unique to either, and oracle-correct trials missed by the fit. Reasons can coexist. Report addresses, offsets, letter forecasts and word credits, false calls, abstentions and overlap counts per class and block. These are finite observed trials in two related biblical books with repeated geometries. No native source has been proposed or opened.

## B5. Who holds which bytes


Each line below is a distinct local Git commit of a hash-bound envelope. Each uses only the committed preceding chain. Duplicate, late, substituted, misbound or uncommitted stages fail. An interruption after publication but before commit requires checking and committing those exact saved bytes. An unavailable or unauthentic original is a hold. No operator may change a forecast or decision after opening future signs.

1. Custodian seals the one draw, publishes fitting signs and whole-phase digest commitments.
3. Custodian releases opaque prefixes.
5. Custodian runs the same keyed reader with the true permutation and the opened prefixes in a separate process. It stores the encrypted original predictions and publishes **only their digest**.
6. Custodian releases continuation signs after verifying that oracle lock.
8. Custodian reloads its sealed oracle forecasts against the earlier digest, runs the same acceptance function, seals the oracle declarations and commits only their digest.
9. Custodian releases source, class, exact offset, plaintext stretch, true key, overlap flags and the two sealed oracle originals. The producer receives no true key earlier.

The phase-specific subprocess receives JSON on stdin. It loads the fixed trusted code first, then denies file, process, network and registry operations during inference. The fit and prefix-only subprocesses never receive the oracle key. The oracle runs under custodian control. Git orders and hashes the disclosed records; principal separation and the actual runtime enforce access.

## How to check the packet

