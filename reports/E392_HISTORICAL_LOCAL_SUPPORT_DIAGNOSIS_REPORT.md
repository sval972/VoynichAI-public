# E392 — The fixed historical reader fails before word assembly

Outcome-informed diagnosis of the closed E391 Paris `quia` control. D1–D3 PASS within the registered diagnostic scope; E391 recognition W2/W3 remain FAIL. No new reading, physical letter boundary, language or cipher identification follows.

All three frozen masks have **zero accepted letter edges**, not merely an incompatible word order. Forward graph reachability stops at column 0; reverse reachability contains only the final column. The only supplied-target state is (0,0), so no first reference letter is supported from the left boundary. The maximum score for every required identity is below the unchanged 4/5 acceptance floor. Margins and maximum scores can occur at different spans; a favorable margin alone cannot pass that floor.

| Mask cutoff | Nonempty width | Accepted letter intervals, any identity | q maximum | u maximum | i maximum | a maximum |
|---|---:|---:|---:|---:|---:|---:|
|100|97|0|193/387|305/512|299/512|77/129|
|130 (primary)|115|0|230/389|264/365|505/669|228/353|
|160|120|0|245/409|257/369|281/380|298/409|

These maxima range over every preserved candidate interval and are diagnostic template similarities, not probabilities. No forced label or threshold change was adopted. The strongest causal conclusion is limited: joining already accepted local letter proposals cannot repair this frozen graph, because there are none. Font variation, non-target ink, resolution, thickness, shared strokes, source/key incompatibility and primed editorial binding remain unresolved possible explanations; this test does not distinguish them.

The producer uses forward/backward DAG scans and supplied-prefix state propagation. An independent auditor uses set fixed points and explicit partial-emission traversal; sorted rational lists reproduce the score/margin extrema and all tied pattern/span references. All 12,273 frozen normalized-pattern records, all 23 identities, all three masks and eight scientific fixtures pass. E391 had already independently checked original source masks and local score generation; this diagnosis hash-binds that exact version rather than claiming a new source transcription. Both storage guards are clean. A pre-registration API import mismatch failed before fixtures or outcome analysis and was corrected, documented in the preserved software log; no old artifact changed.

Every maximizing alternative, accepted-interval list (empty), graph state and exact rational margin is retained in `results/E392/v1/diagnosis_t*.json`. Expected q/u/i/a was used only after the unchanged decoder had refused, never as input to decoding. No new image views, downloads, Voynich features or protected-corpus exposure occurred.

## Plain-language explanation

**Question.** Did the program fail because it could recognize letters but could not join them into the supplied historical word?

**Approach.** We checked all the pieces it had already compared with its supplied printed alphabet, without changing the picture or its rules.

**Findings.** It accepted no letter-shaped piece at all. The problem occurs earlier than putting letters in order. Even the best pieces for the four supplied letters fell below its fixed similarity requirement.

**Limitations.** This does not tell us which visual difference caused the failure, and it says nothing about what the Voynich manuscript means. The historical reference word was supplied beforehand.

**Next step.** Test a different, explicitly declared way of representing compound or shared ink on examples where we know how the picture was constructed. The failed historical reader stays closed, without tuning it to force the supplied answer.
