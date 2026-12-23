# E1613 — Predict one missing internal sign over the full alphabet

E1607's strong local signal was demonstrated with both candidate signs
supplied. Remove that information. Separate two independent flank
effects from a learned interaction between the two immediate neighbors.
Use a complete masked-word lookup as a stronger context comparator.
Success on a completely unseen masked word requires sharing information
beyond memorizing that whole remainder.

Use the exact E008 derived TRAIN conversion once per phase. Its checksum
history is UNKNOWN_IN_INDEX_COVERAGE, reconciled through E008, E1588 and
E1606–12's exact closed scopes. Keep the full two strict witnesses
separately. No protected, image, raw or external sources. For each
lowercase ASCII retained-tail word at least six signs long, select the
second and penultimate positions as two separate prediction events.
Omit actual manuscript word one as before. Each event hides just its own
sign. Include all words with equal original signs at the two positions.
There is no candidate-presence or observed-letter gate. Give all models
the role of the source word, exact literal length and target slot, and
the full masked remainder. Each law uses a declared subset of those
inputs. The target alphabet is all 26 lowercase transcription signs,
with positive probability for each. No output dictionary, source-word
presence or other query outcome constraint.

## Three complete forecasts

Train all counts outside the query physical fold. For a fixed role,
length and site, the position prior has a half count per sign. Smooth
the left-only and right-only conditional tables with eight position
pseudo-events. ADDITIVE multiplies the two single-flank probabilities,
divides by the position prior and normalizes across all 26 signs.
This combines the two effects without a direct two-flank interaction.
JOINT uses the two exact immediate neighbors and smooths their joint
sign table with eight ADDITIVE pseudo-events. TEMPLATE uses the exact
full masked remainder and smooths it with eight JOINT pseudo-events.
When the entire mask was unseen off-fold, TEMPLATE equals JOINT
exactly. No strength optimization or particular-letter selection.

Require at least 150 targets in 15 groups and 50 unseen-mask targets in
12 groups in each witness. On pass compare equal-group correct-sign
log2 probability in all targets and the unseen-mask subset. Report
exact top-rank hits and ties. Use 2,000 paired fixed-group draws at
1613000 plus ten times witness index plus channel index. Productive
local interaction requires JOINT over ADDITIVE in both cohorts and
witnesses by more than .02 bits and lower bounds above 1e-10. Full
template information requires TEMPLATE over JOINT and ADDITIVE on
all choices by those thresholds in both witnesses. These flags
can coexist. A symmetric ADDITIVE advantage requires beating both
alternatives overall and JOINT on unseen masks. Otherwise unresolved.
No significance or equivalence claim from these descriptive ranges.
This is within-word recovery at known positions and length. It does
not identify the original glyph inventory, word meaning or a language.

Verify complete 26-way mass, deliberate two-flank interaction with
uninformative one-flank marginals, exact unseen backoff, both positions,
actual gzip JSON Lines and complete saved audit. Expected under
one minute per phase, hard caps 180 s, 512 MiB, 16 MiB result and
4 MiB progress. Two exact TRAIN passes. No rerun after native start,
retuning or source expansion. Preserve first failures and partials.
