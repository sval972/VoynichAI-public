# E478 — The unchanged known-script reader fails native weak-label transfer

All47source contexts and94blank controls completed, with no model updates or decoder errors. Literal agreement with the proposed edited-EVA labels has150edit errors across188typed characters:79.7872%. Only one complete proposed label is matched exactly, and three source contexts decode empty. The frozen35%error usefulness gate fails.

Fixed mismatched labels produce225/188errors (119.6809%); insertions can make an edit-error ratio exceed100%. The mismatch gap is75/188, approximately39.89percentage points, passing its fixed20-point gate. Both47white and47median-gray backgrounds decode empty. Those positive controls establish some differential agreement and absence of blank hallucinations under this setup; they do not override poor provisional-label accuracy or establish an alphabet.

Literal target timing states: {'FEASIBLE': 47, 'TIMING_INFEASIBLE': 0, 'UNENCODABLE': 0}. 
All cases and repeated-label coincidences are retained. NFD is secondary and leaves the pooled error counts unchanged. The known-script model, strict codec and preprocessing are exactly those previously qualified, with only the preregistered float-to-uint8 quantization applied to the stored contexts. No word-specific correction, vocabulary or confidence-based selection was used.

Ten correctness fixtures passed. The independent audit separately reconstructed quantization and preprocessing tensors, replayed all141probability sequences/greedy paths exactly (maximum difference0), verified separate edit-distance calculations, target timings and unchanged model weights. This is an implementation audit. The shared model/codec/Pillow/decoder remain disclosed; native labels are not independent ground truth.

Potential causes include known-script training, edited notation, broad contexts with neighboring marks, geometry and material differences. This experiment does not isolate those causes. It provides no language/cipher rejection, sound values, meanings or translation accuracy. The raw-context zero-update transfer branch is closed without a crop, contrast or width sweep.

Outputs were bound before audit. Producer body61.81seconds, guarded run156.26seconds including startup integrity/import work; audit body16.45seconds, guarded audit29.52seconds. All guarded storage checks were clean. New recognition artifacts occupy3,929,256bytes. CPUone thread, no requestedGPU, cloud, network, install, model training or manual views. Same f85_f86TRAINsource only; protected native text and FINALremain closed.

Next carry the failed native transfer and successful known-key controls into the internal methods addendum. Further native recognition requires an independently justified source/word/label question; provisional image alignment cannot become a translation by model agreement.

## Plain-language explanation

**Question.** Can the handwriting reader that works on known medieval text also read these manuscript contexts?

**Approach.** We used it unchanged on all47contexts, compared its output to provisional typed readings, and included blank pictures and deliberately wrong labels.

**Findings.** It makes too many errors to use as a manuscript reader. It agrees more with the proposed labels than wrong labels and stays empty on blanks, but those checks do not rescue its poor accuracy.

**Limitations.** The proposed labels and word boundaries are uncertain. This failure does not tell us the manuscript's language or explain which difference caused the reader to struggle.

**Next step.** Preserve this negative result and seek better independently grounded image/text evidence before another recognition intervention.

[Protocol](../experiments/E478_NATIVE_WEAK_LABEL_TRANSFER_CANARY_PROTOCOL.md), all metrics, independent audit.
