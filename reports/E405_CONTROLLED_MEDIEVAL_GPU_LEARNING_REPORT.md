# E405 — Longer controlled medieval learning still collapses to blanks

The fixed80-epoch paired/mispaired experiment completed all10,240 updates. P1/P4/P5 pass; P2/P3 fail. Both endpoint models decode empty strings for all32 real TRAIN lines:4,446 character edits /4,446 target codepoints, CER100%, zero exact lines. Correct image/label pairing does not produce a recognition advantage over the deliberately mismatched control under this fixed configuration. All32 white and32 median-intensity backgrounds decode empty in both arms. Joint TRAIN readiness fails; protected evaluation remains closed.

This uses unchanged E402 raw labels/alphabet/full height32 views and E403 finer horizontal timing; all32 are newly length-feasible, including the preserved old row16 failure. First feasible cyclic donor rotation is7, with unchanged target frequencies and distinct recipient labels. Both79,924-parameter networks start identically, with seed405001 and frozen80 orders. Each arm receives5,120 source/white updates; fixed Adam0.001, clip5, GPUfloat32 network and E404 CPUfloat64 CTC. No endpoint selection, language model, beam search, normalization, cropping, protected evaluation or native data. The final epoch mean source losses are3.06109 paired and3.25623 mispaired. Lower loss does not yield readable predictions and cannot certify visual recognition.

The independent audit checks every update's order, role, donor, positive finite cost and gradient norm; hashes all17 model/optimizer checkpoints and checks finite moments plus exact optimizer step counts. Initial weights match the declared seed. All384 initial/endpoint source/white/median emissions replay exactly on the same GPU; independently decoded characters, edit distances and aggregate scores agree. NumPyfloat64 CTC per-target costs differ by at most1.06582e-14. The full10,240-gradient/optimizer trajectory is not independently replayed; checkpoint structure and emission replay are the narrower verified claims. Six scientific fixtures passed before source tensors.

All nominal cases, negative outcomes, per-update records, donor plans, epoch orders, initial/end logits and17 checkpoints are retained. Producer guard325.76s (about5.4min, faster than8–20min advance estimate); independent guard15.03s; both physical event checks clean. No runtime cap, physical fault or Azure requirement. Source row values are reused from E402 exports, without a new Parquet codec pass; only32 TRAIN values enter research. Native47/28/26 and CATMuS70/5/5 allocations remain; protected research values stay closed. This does not establish the cause of collapse, generalization, manuscript graphic units, a key or translation. E402/E403 failures are unchanged.

## Plain-language explanation

**Question.** Does this image reader learn to read real medieval handwriting when trained longer, and does matching each image to its correct text matter?

**Approach.** We trained two identical small readers for a fixed number of steps. One saw the correct text; the other saw another line's text. We also taught them that blank backgrounds contain no text, and checked their saved outputs independently.

**Findings.** Both learned to return nothing on blank backgrounds, but they also returned nothing on every real line. The correctly paired reader had a lower training loss, yet it still could not read. This test failed its recognition requirements.

**Limitations.** This is one small model and one fixed training setup. The failure does not show that medieval handwriting or Voynich cannot be read; it shows this setup is not ready. We have not tested unseen lines, and no manuscript translation follows from this experiment.

**Next step.** Diagnose whether the loss, resolution or learning setup explains the blank readings using the preserved TRAIN outputs and controlled tests. Keep unseen data closed until a separately registered model passes readiness controls. Continue native-text mechanism research independently.
