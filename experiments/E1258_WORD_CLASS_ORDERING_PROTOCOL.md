# E1258 — Short context and edge position inside exact word classes

4 November 2026. Cycle 37 block 4. One producer and one auditor pass
on each phase's two exact E1255 output ledgers. Four literal hash
lookups miss the bounded index. Preserve E1255's variable, singleton
and capped classes and all fitting occurrences. E1255 and E1257
record their prior TRAIN exposure. No source frames, raw text, images,
historical, protected or external input.

For each view and fold fit on all admitted noninitial word occurrences
from the other four physical folds. Retain the fixed E1182 grouped
alphabet. The query is an entire alternative spelling with first
glyph, last glyph, length and directed adjacent-transition counts
supplied by its E1255 class. Score every candidate in the class and
normalize separately for each of these three models:

- UNIFORM gives all class forms equal mass.
- CONTEXT predicts the second glyph from the first with half a count
  per alphabet member. Subsequent glyphs use the previous two glyphs
  with four pseudo-events from that same smoothed one-glyph context
  law. Predict from left to right in recorded order.
- EDGE predicts positions after the first from independent glyph
  rows for second, interior, penultimate and terminal, with terminal
  then penultimate taking precedence. Fit those rows with half a
  count per alphabet member. The last unit's EDGE term cancels within
  a class. Word length and endpoints remain supplied in every model.

Use the unchanged E1255 support gate before evaluation. Score all
variable occurrences without vocabulary filtering. Primary contrasts
are CONTEXT minus EDGE and each rival over UNIFORM in log₂ probability
per word, averaged within each group and then equally across groups
with variable words. Use 2,000 paired group resamples with seeds
1258000 and 1258001. CONTEXT_ORDERING_GAIN requires CONTEXT to beat
both rivals by more than .02 bits per word with both lower bounds
positive in each transcription. EDGE_ORDERING_GAIN requires the
opposite joint result for EDGE. Otherwise UNRESOLVED. If support fails,
UNASSESSABLE_WORD_CLASS_ORDERING with no effects.

Also report scores and physical group counts for classes with zero
off-fold attested alternatives. This is a declared descriptive
diagnostic, with no replacement criterion. Compare raw directions
only as conditional forecasts. Different smoothing and row tying
remain, and a model win does not identify a historical mechanism,
phonology or meaning.

Qualify fold isolation, class support, exact normalized probabilities,
known context and position cases, and actual-entry JSON transport.
Forecast under 45 seconds and 16 MiB per phase, caps 300 seconds and
16 MiB per output. Preserve original partials and retire unused passes.
