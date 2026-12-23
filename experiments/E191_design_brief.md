_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E191 — Prospective historical FIT pixel-reader design

E190 tests training geometry only on invented symbols. Its original exact-replay verifier failed after changing array memory layout; a separately registered layout correction retains the same exact gate. No historical experiment may start before that full replay passes.

The next question is whether two local readers can learn correspondence between pixels and unchanged literal exports in the four already acquired FIT sources. Reuse all 176 E170/E172-qualified lines and the same four source images, polygon masks, source boxes, documentary labels, 32 classes and frozen cyclic mismatches. Do not acquire or inspect CAL/FINAL/unselected/author-test/native images or labels. No language identification or Voynich transfer inference follows from recognizing this known script.


At endpoint600, report all four arms, both fixed greedy and beam32 decoders on original FIT views and the same80 generated backgrounds, plus each source/original92-versus-added84 subset. Primary correspondence prediction: both paired beam readers have lower CER than their own mispaired control in each source. Separate source-fit prediction: both paired arms at most50%CER in each source. Strict generated-background refusal: zero nonempty paired outputs with either decoder. Joint requires all three. These engineering predicates do not certify glyph truth, natural-paper refusal or unseen-source reading. E172/E174/E177 and their failed gates remain unchanged; no CAL winner selection.

