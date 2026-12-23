# E203 — Naibbe ambiguity witnesses through the original encoders

2026-10-04. Outcome-informed constructive verification of E202 known-answer witnesses; no native/corpus input.

## Result

Actual source execution reproduces20 fixed ciphertext collisions with56 distinct normalized plaintext plans in BOTH original v1 and v2:112 encoder runs, zero ambiguity retries, unchanged tables/functions and legal card multisets. Each selected path has independently verified strictly positive rational mass under the specified ideal random-choice model. The shared ciphertext gives the same original decoder output regardless of which plaintext generated it.

This confirms that the separator ambiguity is reachable through the source encoders. It is not an artifact of our inverse parser or a proposed Voynich reading. The runs use scripted legal random outcomes to demonstrate possibility, not ordinary random seeds or a measured error frequency.

## Preserved default-deck correction

The original E203 v1 contract incorrectly asserted that both source versions default to78 cards. The original encoder actually defaults to52; v2 defaults to78. That assertion failed before encoder function bodies or witness outputs. Its protocol/code/preregistration/log and failure remain unchanged. Registered actual-default v2 corrects only the deck flag/weights and corresponding probability denominator, retains all20 cases/functions/other gates, and writes a separate results directory. The original failed assertion is not retroactively passed.

## Every selected witness

The20 cases are E202's first case-index intrinsic ambiguities; they are outcome-informed, dependent constructed examples, not independent historical samples. All one/two-token plaintext streams for these glyph strings are retained; one source plan per stream is selected by a frozen lexical rule.

| E202 case | Ciphertext | All distinct normalized streams | Streams | Encoder runs |
|---|---|---|---:|---:|
| 0 | olol | aa, ee | 2 | 4 |
| 2 | olchey | ac, ae, apo | 3 | 6 |
| 3 | olcheey | ad, au, auo | 3 | 6 |
| 4 | olchedy | aao, ae, apn | 3 | 6 |
| 8 | olshedy | ai, iao, ie, ipn | 4 | 8 |
| 11 | oldaiin | an, eno, er | 3 | 6 |
| 12 | olaiin | ao, ea | 2 | 4 |
| 23 | olor | aa, eo | 2 | 4 |
| 24 | olokchdy | ab, ega, eini | 3 | 6 |
| 25 | olokedy | ac, eiie | 2 | 4 |
| 26 | olcheedy | ad, ar, aso, aun | 4 | 8 |
| 27 | olar | ae, es | 2 | 4 |
| 28 | olokchey | af, egc, eine | 3 | 6 |
| 29 | olokchy | ag, eget, eint | 3 | 6 |
| 30 | olokchedy | ah, ege, eine | 3 | 6 |
| 32 | olokal | al, ego, eiin | 3 | 6 |
| 33 | olokar | am, ege, eiis | 3 | 6 |
| 34 | oldal | an, ea, eno | 3 | 6 |
| 35 | olal | ao, en | 2 | 4 |
| 36 | oloky | ap, ego, eiit | 3 | 6 |

In the first example, `aa` is respaced into two singletons, each encoded as `ol`; removing their separator produces `olol`. The alternative `ee` is encoded as one qualified bigram with the same glyph string. Both source versions emit these two different normalized streams as exactly the same final ciphertext. The BASIC/compound decoder returns `ee` for that ciphertext. All exact table codes, source token sequences and RNG traces are saved.

A path mass multiplies the requested unigram/bigram respacing probabilities, the ordered card-prefix probability without replacement, and the single3/100 separator-removal factor when two tokens are joined. An independent falling-factorial calculation agrees exactly. This is the probability of one sufficient path under ideal independent draws/uniform deck permutations, not total ciphertext probability, an empirical PRNG guarantee, a language posterior or an estimate of whole-message recoverability.

## Verification and limits

Fifty-eight source-free scientific fixtures pass before execution. Independently selected original function ASTs, a separate scripted-RNG/card-filling algorithm, independent plan selection and combinatorial path masses reproduce all112 traces/tokens/ciphertexts. A separate reconstruction of the supplied decoder policy verifies the common outputs. Shared original function bodies are disclosed; there is no independently reimplemented full encoder claim. Optional output handles stay None; pandas, repository imports/main/top-level/file functions never execute.

All five constructive gates pass in registered actual-default v2. All source bytes/hashes/prior seals and failed v1 evidence are retained. Both successful guards have no new storage events. No source/corpus/manuscript text, CAL/FINAL, Azure, reset, publication or contact entered this experiment. Michael A. Greshko(2025), DOI10.1080/01611194.2025.2566408, remains credited and source citation/license headers are preserved.

This is an exact small ambiguity of normalized letter streams with optional erased separators. It does not establish the article's exact published settings, refute human language-assisted interpretation, identify a historical cipher/key/language, or decipher the manuscript. Successful isolated v2 token decoding and unsuccessful universal separator recovery remain separate results. Context might resolve a particular alternative; ciphertext uniqueness alone cannot.

## Plain-language explanation

**Question.** Can the original cipher program really produce the ambiguous examples we found, or did our test invent an impossible case?

**Approach.** We fed the original encoders legal choices for token sizes, card order and space removal. We checked that the decks kept every card, that no program rule changed, and that each path could occur with positive probability.

**Findings.** Both encoder versions can produce the same ciphertext from different normalized text. The `aa` versus `ee` example survives actual execution. A decoder that picks one reading can therefore choose incorrectly.

**Limits.** These examples show possibility, not how often it happens in real messages. They do not tell us Voynich's language or letters. Our first check also contained a wrong assumption about deck defaults; we preserved it and corrected the contract before rerunning.

**Next step.** Treat segmentation uncertainty as part of the mechanism. Develop a bounded whole-message/context comparison or a fixed TRAIN-only compatibility study with known-answer and false-positive controls, without promoting coverage or statistical resemblance into translation.

[Corrected protocol](../experiments/E203_naibbe_reachability_protocol_v2.md), [original failed contract](../experiments/E203_naibbe_reachability_protocol_v1.md), all source traces, [verification](../results/E203/v2/validation.json), [separator experiment](E202_NAIBBE_SEPARATOR_RECOVERY_REPORT.md).
