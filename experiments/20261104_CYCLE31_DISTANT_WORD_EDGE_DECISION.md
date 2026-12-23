# Cycle 31 — Can the first glyph predict the last beyond local spelling?

E1221 and E1222 compared fixed position coordinates for interior
glyphs after supplying both neighboring sides. Neither variant
passed its joint positive or equivalence criterion. The result
does not answer whether the actual identity of an early glyph
carries information to the end of a word. A test of glyph identity
can separate a distant dependency from the need for a slightly
longer contiguous context.

## Selected comparison

Use final glyphs from admitted tail words of grouped length 6–12.
Give all rivals the exact length and the last two already observed
glyphs. Under an order-two spelling and stopping law, the final
glyph at this length depends on the immediately preceding pair,
the supplied age and the stop decision. Its baseline conditional
probability is emission times stopping, normalized over candidate
final glyphs. Use the strongest frozen off-fold AGE_SEP baseline,
with a shared fitting-only calibration available to all rivals.

One alternative also sees the first glyph of the same word.
Another instead sees the third glyph back from the target, the
nearest omitted contiguous history. These are always distinct
positions in the chosen lengths. Give both alternatives the same
categorical capacity, penalty and fitting events. A first-glyph
advantage over the local law and its third-back rival would support
distal conditioning on this endpoint. A third-back advantage
would support a contiguous extension at these positions. Both
could help, or the evidence could be insufficient. This does not
identify word roots, affixes, or historical cause.

## Prior work and limits

E1183's third-context comparison scored complete word emissions and
found no joint benefit. It did not compare a distal first glyph
with third-back memory on matched final events. E032 modeled the
r/m choice at line ends, E1187 tested terminal-word stopping, and
E1213–E1222 tested position signals rather than the first glyph's
identity. E1175's internal echo result concerns repeated substrings.
No previous exact scope is reopened.

Before registration check exact TRAIN identities and histories,
fix support and .005-bit decision margins, and qualify normalized
conditional scoring including unseen category fallback. Use only
eligible derived TRAIN frames and sealed numeric controls.
No raw, protected, image, external or historical input. Require
identical folds and target lengths for all rivals. No feature,
penalty or scope sweep after scoring. This decision opens no payload.
