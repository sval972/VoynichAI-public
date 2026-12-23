# E093 design brief — Length-conditioned order references

Keep all E091/E092 models, actual candidate requests and scoring rules fixed. Register99 new references that shuffle candidate records only among equal-length positions within each original segment. Length is the normalized word/cipher-slot length, including for UNK candidates, not the length of the printed UNK marker. This preserves the complete word-length sequence and the candidate multiset.

Freeze length annotations from the already exposed known-key controls before scoring. Use the same permutations for all three models and repeat maximum-ratio model selection per reference as E092 requires. Preserve exact ties, duplicate/invariant permutations, actual score identity with E091, and movement of token IDs versus candidate-list values. Report every group and compare with the previous unrestricted-reference ranks descriptively; stricter conditioning does not mathematically require every finite-sample rank to weaken.

The hypothesis is that some order evidence survives beyond word-length pattern, while some weakens. This remains an exploratory known-key, supplied-language control. It does not establish semantics, a cipher family, native language, or rejection of all structured generators. No new fitting selections, model parameters or native text.
