# E070 - Isolated external attack-kernel fidelity, v1

Frozen2026-09-24 before executing any acquired definition. Inputs: E069 pinned attack_lib.py and associated MIT license only; no corpus or external module imports.

## Questions and predictions

Verify the source's TrigramLM normalization and per-triple scores independently. Observe optimizer quality on exhaustively enumerable mappings, separating numerical fidelity from global optimality. Predict class_arrays deletes unmapped units before constructing triples, so a missing interior symbol may produce a new triple; no unknown-token repair is applied. Expect no line-crossing triples and parity selection as documented. Undefined match-index denominator should return NaN; empty selected data may raise an exception. Such behavior is a result, not a test failure.

## Frozen design

Extract only TrigramLM, class_arrays, attack, heldout_bits, scrambled and match_index AST definitions in original order. Supply numpy, math, random and Counter. Do not import the external module, execute its CLI, load its corpora, call BPE or use fitted published parameters. Record exact definition/source hashes and retain license.

LM stream is 'abacabadabacaba' repeated7 times with d replaced by c: three letters. Reference probability is independent scalar additive-half unigram/bigram/trigram interpolation weights0.1/0.3/0.6. Check all27 triples and row normalization. Anchor fixture 'ab?cab' checks observed unknown-character deletion independently. Include max_alpha=2 truncation on the same stream and compare all8 triples.

Attack fixtures for m=2,3,4 use six explicitly listed integer-class lines: [0,1,0,1,1,0,1], [1,0,1,0,0,1], [0,1,2,0,2,1,0], [2,1,0,2,1,2], [0,3,1,2,3,0,2,1], [3,2,0,1,3,1]. Reduce every id modulo m, preserving line breaks. Train on even lines and score odd lines. Four seeds0,1,2,3; four restarts per call; deterministic repeat every call. Enumerate every mapping with per-letter capacity ceil(m/3), compare returned score to brute maximum, and verify no allowed improving reassignment/swap remains. Global gaps are observations, not a correctness gate. Record frequency-weighted mapping agreements only if truth exists; these optimization fixtures have no encryption truth, so do not report recovery accuracy.

Boundary fixtures: mapped-only line; unmapped interior; unknown endpoints; separate short lines; parity; no eligible line; all selected symbols unmapped; no odd-line triples. Check exact output triples and exception types. Three match_index calls for m=3 using the same fixture, restarts4,seed0: anchor0,anchor-1000,anchor equal to measured scrambled score from first call. Verify mapping score, seeded within-line scramble and normalized index independently; expect NaN in the latter two. Repeat every line-order reference independently with random.Random(seed+99).

Budget: at most24 direct optimizer calls plus6 internal match_index optimizer calls, no data beyond these fixtures; CPU under2 minutes, disk under5MB. No GPU/Azure, native files, training/validation/test exposure or new acquisition. Save all observed edge cases. Tests cover independent reference formulas and extraction safety; verify prior seals, source hash, fixture identities and all returned values before report/commit. Plain-language report required. Do not treat tiny optimization success as robustness or translation evidence.
