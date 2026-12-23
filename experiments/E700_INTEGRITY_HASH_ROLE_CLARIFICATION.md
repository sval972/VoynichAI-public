_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Integrity reads and semantic answer isolation

Frozen-binding verification uses `tools/run_positional_inventory.py::sha`,
which opens each bound file and reads raw bytes. Input manifests also bind
separate truth files. Therefore integrity verification can read truth bytes
to its pure inference/scoring function.

Older E693/E695/E697 receipts using `truth_file_opened:false` or equivalent
overstate the claim if interpreted as no filesystem opens. Preserve those
receipts. The accurate claim is: truth labels/target words/cuts/key records
were not parsed for inference, and the qualified pure solver/scorer interface
did not receive them. Input construction necessarily used truth to encode the
known controls. Prediction outputs were frozen before labeled evaluation.

E700 records the distinction explicitly: `truth_labels_parsed:false` and
`integrity_hash_reads_may_include_truth_bytes:true`. Its all-candidate scoring
also discloses that teacher knowledge defines the oracle neighborhood; this
is not blind key recovery. No earlier source, score, key result or split is
changed by this clarification.
