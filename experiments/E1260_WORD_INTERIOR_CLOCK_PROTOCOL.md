# E1260 — Edge-relative context in complete fixed-edge interiors

4 November 2026. Cycle 38 block 1. One producer and one auditor pass
on the corresponding E1255 outputs for each EVA view. Four literal
hash queries miss the bounded index. E1255, E1258 and E1259 document
TRAIN exposure and original scope. No source frame, raw transcription,
external, historical, image or protected input.

For each original variable-class occurrence restrict its candidates to
the observed second and penultimate glyphs. The first and last glyphs,
length and all directed adjacent transition counts are already fixed.
Keep singleton restrictions as support dispositions. Fit all laws
only on admitted noninitial words outside the query's physical fold.

POOLED is the E1258 forward two-glyph law, using the same smoothed
one-glyph prior and four pseudo-events. START and END add the
corresponding one-based distance from the start or end as a conditioning
address, each with four pseudo-events from POOLED. Fit their address
tables on the same events for which both distances are in 3–7 and the
glyph lies strictly inside the fixed first and last two glyphs.
Apply the new rows only when the two distances differ. All other
factors, including transitions into the last two given glyphs, use
the same POOLED law. Each law multiplies word factors then normalizes
over exactly the same restricted alternatives. END uses length and
does not inspect future glyph identity to select an address.

Require 30 fixed-edge variable occurrences in at least twelve original
classes and eight physical groups per view. Additionally require
fifteen such occurrences in six groups with different eligible
clock-addressed event inventories among their candidates. Determine
this support from class forms, without model probabilities. Otherwise
UNASSESSABLE_INTERIOR_CLOCK_SUPPORT with no effects. Preserve all
eligible words and fit all off-fold words, including singleton classes.

Score END minus START, END minus POOLED and START minus POOLED in bits
per variable word. Average first within physical groups, then equally
across contributing groups. Use 2,000 paired draws with seeds 1260000
and 1260001. A clock wins if it beats both rivals by more than .02 bits
per word and both lower ranges exceed zero in both views. Otherwise
UNRESOLVED. No margin, address, fold, or subset changes after access.

This is a complete-interior ordering test at supplied glyph counts and
edges, not a prediction of lengths or a writing-direction inference.
Related witnesses and adaptively reused TRAIN limit interpretation.
Qualify reflected addressing, fixed-edge restriction, fold isolation,
exact probability normalization and actual-entry JSON transport.
Forecast under 45 seconds and 16 MiB per phase, cap 300 seconds and
16 MiB output. Preserve partials and retire unused passes on failure.
