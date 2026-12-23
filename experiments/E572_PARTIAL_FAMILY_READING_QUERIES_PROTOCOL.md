# E572 — Possible readings must share one rule

Register before query computation. This is an outcome-informed source-free qualification using unchanged E570 inputs and audited E571 partial families. No natural/native text, new lexicon, image, prior or fresh validation. Do not treat witnesses as exhaustive domains or marginal possibilities as a joint reading.

For each requested existing lexical word/raw equation, force a family's bindings as singleton equations and add all requested equations to unchanged solve_cribs. A compatible local extension has injective full completions in the supplied common domain. Return POSSIBLE on any verified extension, even if search is capped; this proves existence only. Return IMPOSSIBLE only when the audited family cover and every local search are complete and no extension fits. Otherwise return UNKNOWN_CENSORED. Family soundness and domain are rechecked, but completeness is inherited from the hash-bound qualified producer, not inferred from an arbitrary list.

P1: 14 new correctness fixtures plus 12 family and 10 crib fixtures pass (36 total). Include positive capped witnesses, negative censoring, empty evidence, complete zero, outside-lexicon refusal, unsound-family refusal, opaque relabeling and incompatible marginals.

P2: all 1,536 cases, every raw type/candidate-word marginal, and every candidate occurrence-reading vector (including the empty vector) agree with independent enumeration of all 120 complete keys. Keep every query result; no omission after seeing outcomes. Joint vectors use original occurrences, not only unique raw types. Oracle directly tests full lexical images and exact shared word equations, without importing either solver.

P3: vocabulary [a,b], observations [0,1], has both a/b possible at each position, but joint [a,a] and [b,b] impossible. Different positions cannot silently choose unrelated keys. Preserve this counterexample.

P4: fixed E571 extension case [a,b,c,ac]/[0,01,1], partial family a:0,c:1 admits b for01 when b:01 is supplied. A witness domain [ac] alone would omit that possibility. Repeat01 twice under one completed rule must allow the four b/ac combinations. Store this separately, keeping generator key only as an audit illustration.

Caps: 10,000 local nodes, 256 local solutions, 256 family calls per query; 180-second producer budget, checkpoint each 64 cases, expected below 3 minutes and 30 MB local CPU. If budget ends, preserve partial outputs and CENSORED rather than restart or enlarge. Freeze producer outputs before the independent 120-key enumeration. A separate audit checks each positive extension's full completion soundness and every negative/censored outcome. No claims of reading uniqueness, translation or native unit truth. Plain-language report, state milestone and local commit. After qualification, consider mechanically selected known TRAIN controls with hidden boundaries.
