# E1430 — Does q-count side information carry across disjoint bases and lines?

Cycle 71 block 5. Select a transfer test inside TRAIN. E1429's
exact base forecast improved counts, while sharing a side
state still helped. Repetition of a few bases or dependence
within a single line could account for that residual. Test
two panels that share neither exact bases nor lines. Park
protected variants and new acquisition.

Use E1429's exact scored words and lexical probabilities.
Reconstruct both from the original E1165 TRAIN frames and
verify the phase-specific E1429 numeric identities. Keep its
off-fold fitting and forced-base policy. Assign each exact
stripped spelling to panel 0 or 1 by the low bit of the first
SHA256 byte of the ASCII string prefixed with `base:`.
Assign each line independently using the same rule with
`line:` and the decimal source index. Retain a target only
when the two assignments agree. Never move a base between
panels or include a line in both. Keep every line identity and
the discarded target counts. No hash seed search.

For each retained line, predict its selected q count under
E1429's fixed plus/minus count law. INDEPENDENT draws a uniform
sign separately for each panel on each side. SHARED uses one
uniform sign for both. The complete marginal forecast for
each panel is identical. Score all sides with at least one
selected target in each panel, including neutral factors.
Require 20 sides in 15 physical groups per witness where both
panels have a line with distinct sign factors. Use a 1e-12
relative tie rule. Equal-group bits per scored side, 2,000
resamples with seeds 1430000/1, and the E1416 zero rule.
CROSS_PANEL_GAIN requires both means >.01 with positive lower
endpoints. Mirror for INDEPENDENT_GAIN. SMALL_GAP requires both
ranges inside [−.01,.01]. Otherwise unresolved.

Four exact E1165 frame and two E1429 numeric TRAIN passes.
E1404 history and E1165/E1429 records establish reuse. Use
floating versus exact count coefficients, direct mixture
versus sequential state scoring, and check panel invariance
and scope on owned fixtures. 90 seconds and 4 MiB per archive.
No frame outside TRAIN, raw, annotation, image, external or
protected access. Preserve failures and retire unused passes.
