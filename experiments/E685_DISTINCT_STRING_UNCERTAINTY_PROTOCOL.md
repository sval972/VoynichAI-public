# E685: distinct-string uncertainty and character error in the fixed reader

E684 is complete: M2 selects 220 exact/77 wrong later-page strings, with 234
abstentions. This experiment is a **post-E684 exploratory diagnostic**, registered
before its new uncertainty/character-error outputs. All data remain exposed
Copiale DEVELOPMENT; no new blind-evaluation claim. No prior, key, output,
reference, normalization or source rule may be changed to improve this result.

Questions: (1) Are residual line errors sparse character errors or extensive
corruption? (2) Does a strong conditional model preference identify reliable
readings, or can the same model be confidently wrong within supplied choices?

For both frozen U0/M2 priors and every 1,769 E683 source lattice, preserve any
reachable-unknown whole-line abstention. For complete lines, compute exactly
the sum of the prior probability over **distinct projected strings** accepted
by the source lattice. It is incorrect to count multiple source paths emitting
the same string multiple times. Use a finite epsilon-NFA for literal projected
arc chunks, determinize via epsilon-closed state subsets, then combine with
the fixed LM context. Sum exact rational weights plus EOS at accepting states.
An accepting state may also have outgoing arcs (prefix-related strings).

Report top-string probability divided by that distinct-language mass. This
is a conditional preference under a restricted known-key relation and small
prior, NOT a calibrated probability of historical truth. Separately report
the reference's conditional mass only if it belongs to the supplied relation.
Keep the page-51 mismatch and every incomplete/censored line.

Fixed inclusive confidence thresholds: 9/10, 99/100, 999/1000, 9999/10000.
For each model, threshold and TRAIN/PROBE/ALL group report unique-top accepted,
exact, wrong, abstained, tied, and computationally censored with all-row
denominators. Do not select/tune a threshold based on these exposed results.
Also retain source-only singleton vs multiple strata so source certainty is
not confused with model confidence.

Compute unit-cost Levenshtein edit distance between E684 unique predictions
and unchanged letter-projected references. Report summed distance/reference
characters and exact-line counts on fully computed complete rows, with all
abstentions/censors and their reference-character totals shown separately.
No fabricated full-corpus CER from an omitted incomplete subset. No manual
error taxonomy or target repair in this experiment.

Qualification: >=16 scientific fixtures plus 1,024 seeded small source-free
questions, both model orders, exhaustive distinct-string set/mass comparison.
Cover epsilon, duplicate paths, overlapping chunks, prefix acceptance, EOS,
correlated cipher memory, exact rational thresholds, unseen LM contexts,
unknown abstention, per-line resource censor, edit distance and immutability.
Independent auditor reconstructs distinct languages for small cases; actual
audit uses an independent output-prefix union recursion over original lattice
arcs (no producer determinizer). Check all masses, top-score inclusion, every
confidence threshold, distances and aggregate denominators.

Freeze source/prior-only masses before loading reference text for diagnostics.
Freeze each output stage before audit. Sourcefree controls before actual work.
Limit 100,000 deterministic product states per line/model and 600 seconds per
phase. Checkpoint each completed line/model; stop marker
cache/E685_STOP_AFTER_CURRENT_LINE. Retain censors; no cap raise or alternative
algorithm rescue after a censor. Artifact budget 128 MiB, local CPU only,
expected seconds to several minutes. Notify before a long-capable actual run.
No new source, protected native data, image, GPU, Azure, installation, contact,
publication or reset. All physical Disk154/NTFS140 events halt research.
Close the supplied-key prior-diagnostic cycle after this bounded experiment;
use its limitations to choose a more direct native research step, rather than
expanding prior orders or tuning models on these answers.

Predictions: P1 finite controls reproduce exact distinct-string masses;
P2 each complete top score is at most its language mass and singleton
confidence equals one; P3 no incomplete row becomes a reading. No accuracy or
calibration improvement is required. Plain-language report, source/math audit,
state refresh and local commit required.
