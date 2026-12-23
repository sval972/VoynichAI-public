_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E155: Ordering is learned strongly on the practice page, weakly on the new picture

2026-10-02. [Protocol](../experiments/E155_nonlinear_order_protocol_v1.md), all metrics, operation ranges, [verification](../results/E155/v1/validation.json).

## Frozen ordering diagnosis

Both exploratory ordering predictions pass. Correct feature order produces fewer paired greedy edits than every one of20fixed permutations on each source scope. Source1FIT has145original edits versus a521permutation median; exposed source2has557versus569.5. The source2advantage is small and all its original lines remain incorrect. No weight, image, tokenization or decoder was changed.

| Source scope | Paired original errors | Permutation median (range) | Original better than draws | Prediction |
|---|---:|---|---:|---|
| source1_fit | 145 | 521.0 (510–531) | 20 / 20 | pass |
| source2_exposed_transport | 557 | 569.5 (563–579) | 20 / 20 | pass |

The 3,648 outputs include reverse, half-rotation, mean and20permutations for both arms on76total rows. Argmax class histograms remain identical under all multiset-preserving controls; adjacency/collapse and reference order change. Features already contain overlapping context windows. Scrambled windows are not images of real handwriting, and this is not a writing-direction test. The two source scopes are dependent/reused controls, not independent inferential replications.

## Output length and edit operations

Paired original source1greedy emits534characters against671reference characters, with613nonblank argmax frames and79adjacent repeated nonblank frames:613−79=534. Summed per-line absolute length lower bounds are137of145edits. Across all optimal edit alignments, summed deletion counts range139–140, insertions2–3and substitutions2–4. Each operation's extrema are marginal; maxima/minima need not occur together.

Paired source2greedy emits330characters against681, with378nonblank frames and48repetitions:378−48=330. Summed per-line absolute length lower bounds are365of557edits; these exceed the net351character shortfall because line-level over- and underproduction do not cancel in the bound. Optimal-alignment deletion counts range361–371, insertions10–20and substitutions166–186. These counts diagnose exported-string errors; they do not localize missing physical glyphs or assign a causal mechanism.


## Verification and next step

Twenty-eight scientific fixtures pass. The verifier reconstructs controls/forward logits/paths/edits and all96aggregates, builds full optimal-operation vector sets for152original outputs, and requires exact agreement with the original frozen E153/E154greedy transcripts. A pre-execution amendment moved progress flushes into the required every200output boundary; initial registration/runner are retained, with no scientific setting change. All prior hashes pass.

Next test the frozen models on constructed letter-free gray, illumination and noisy backgrounds. Empty-feature success alone does not establish refusal on textured input. These controls remain synthetic and cannot certify absence of writing on actual manuscript paper.

## Plain-language explanation

We kept the reader fixed and scrambled the order of the image features. If it uses the page's ordering, scrambling should hurt its score. It does: the effect is very large on the practice page and small on the second picture. That suggests it learned useful patterns, but they transfer poorly.

The reader also leaves out many reference characters. Most practice-page errors can be accounted for by output being too short. On the second picture it has both a severe length problem and many wrong characters. These are mathematical comparisons of strings, not identifications of particular missing manuscript marks.

Next we will check whether the reader invents letters on generated backgrounds with no writing. It currently handles pure empty input, but that is easier than handling gray or noisy paper-like input. None of these results deciphers Voynich.
