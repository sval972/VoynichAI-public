_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E071 - Separate-passage unknown-key controls, v1


## Questions and predictions

Does a key estimated from one passage transfer to different passages under a known simple substitution-plus-anagram model? Prior pooled E066 estimates and evaluates on the same12000 words. Here key estimation and final evaluation must be separate. Expect shorter estimation text to expose missing/rare-symbol and local-search failures. Word recovery remains bounded by the fitting dictionary and anagram ambiguity even for a correct key. All outcomes, including failures, are retained; no new acceptance threshold or native-language inference follows.

## Corpus selection and roles

GEN/EXO fitting dictionaries are unchanged. From each view's eligible nonempty LEV token sequence select zero-based positions4000:7000 for key estimation (3000 words). LEV remains a calibration source, not a vocabulary-fitting source. After search outputs and selected starts are frozen, select NUM4000:5000 and DEU4000:5000 (1000 words each) for evaluation. These token intervals were excluded from E055/E057 queries; confirm token-ID disjointness. Source books themselves have undergone earlier preparation/exposure and are related translations. No claim of an untouched source collection or main manuscript confirmation.

Select in original verse/token order using E055 outputs/eligibility unchanged. Minimum-length failure aborts without replacement. Alphabet is fitting-lexicon symbols only. Any selected symbol outside that alphabet aborts the relevant preparation/evaluation phase; no spelling normalization, dropped words or alphabet expansion. Key-estimation input alone sets integer-radix base alongside fitting vocabulary; evaluation uses direct string bags and cannot change it.

## Search, freezing and evaluation


Choose one start per view by maximum LEV bag-hit count, tie lowest start. Save selected key/output hashes and time in a freeze artifact before evaluation selection/reading. Evaluate all four starts for sensitivity, identifying the selected result as primary. Correct-key and selected-key bag hits and frequency-decoded exact words, oracle target-in-dictionary coverage, character-weighted key accuracy, and observed/unobserved-symbol agreement are reported separately. No bigram/context or vowel restoration is added. Evaluate book-level1000-word totals and 500-word blocks, not statistical population confidence from four related translations.

