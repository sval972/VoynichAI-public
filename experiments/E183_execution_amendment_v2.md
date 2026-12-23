_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E183 execution amendment v2: preserved-prefix continuation


Keep the original E183 protocol, weights, features, 1,088 canonical matrices, fixed four-case selection rule, 75/100 digit arithmetic, 1e-30 comparison, residual tolerances, and original E177 1e-10 failure predicate unchanged. No model fitting or new source/CAL/FINAL/native inspection. This changes execution only.

New driver writes only results/E183/v2. It reads existing v1 matrices 0000..0967 without rewriting them, constructs metadata from their saved arrays, calculates remaining matrices 0968..1087 into v2, then executes the original decimal comparison. All v1 files are frozen by E183_preserved_prefix_v1.json and checked before and after. New verifier reconstructs all 1,088 vector/scalar emissions and both hidden states bit-exactly, including the preserved prefix, and performs all original decimal residual, selection and report checks. It also verifies canonical cross-version matrix paths and the amendment hashes. Original E177 validation remains absent; diagnostic success does not retroactively change its failed gate.

Local registration commit precedes any new matrices or decimal outcomes. Expected remaining CPU 5–15 minutes including verification; under 150 MB total diagnostic archives. Every new matrix and decimal result is preserved separately; progress and Windows storage guard remain in force. If another interruption occurs, preserve all partial files and register another continuation rather than overwrite. Stop on new storage errors. User allowance endpoint around 5% remaining. Plain-language report required.
