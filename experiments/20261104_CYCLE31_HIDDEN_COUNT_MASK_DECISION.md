# Cycle 31 — How much support does each recorded line mask receive?

E1204 measured complete spacing-mask probabilities conditional on
the recorded word count. E1205 measured unspaced glyph likelihood
and the probability of the entire recorded count vector across a leaf.
Neither gives the probability of a particular line's true spacing
mask when every line count on its leaf is unknown. E1225 stopped
before individual-gap scoring. Its failed input scope stays closed.

## Selected comparison

Use only sealed numeric E1204 and E1205 TRAIN outputs. E1205 contains
the unspaced glyph likelihood for every possible word count of every
line, the shared Gamma count prior, and the whole-leaf marginal.
Marginalize all other line counts exactly to get each line's count
posterior. Multiply its probability at the recorded count by the
archived E1204 probability of the recorded spacing mask conditional
on that count. This gives the posterior mass of the recorded mask
for that line, without seeing the actual count on that line or on
any other line during inference.

Compare AGE_SEP with POOLED_FULL on complete recorded line-mask
probability at the same unspaced glyphs and common count prior.
If the improved spelling fit helps recover original boundaries, it
should increase this mass. If its stream-likelihood gain merely
spreads mass among alternatives, it may not. Keep count and within-count
contributions separate and report absolute posterior concentration,
including the fraction of lines with more than half the posterior
mass on the recorded mask. Such a majority implies unique MAP for
that line. Lower mass leaves MAP status unknown.

Freeze the exact sources and independent outside-message
calculations, thresholds and line/group aggregation before opening
numeric payloads. Preserve E1204/E1205 outcomes and all roles.
No E1165 frame, gap scores, mask search, new fit, raw text, source
retrieval, images or protected access. This evaluates recorded
units after fitting on annotated TRAIN, with first word and glyph
units supplied. No claim of recovered physical spaces, meaning
or decipherment. This decision opens no payload.
