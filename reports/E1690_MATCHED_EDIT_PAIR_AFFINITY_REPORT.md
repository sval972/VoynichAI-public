# E1690 — Specific sign pairs help over frequency alone, with no overall edit winner

## In plain language

We compared three ways to change one sign of an earlier word. One
chose a replacement uniformly. A second favored signs common in
the fitting text. The third also learned which pairs of signs are
often interchangeable between otherwise identical words. The models
shared the same earlier donor budget and the same chance of using a
familiar or unfamiliar spelling.

Specific pairs improved unfamiliar-word forecasts over frequency
alone in both transcriptions. The comparison against uniform changes
remains uncertain. The generated pages still miss important patterns,
especially the frequency of adjacent relatives in IT. The next study
will compare edits that change word length. It will test whether
adding or removing a repeated i or e explains more than unrestricted
interior insertions and deletions.

## Frozen evidence

UNRESOLVED_EDIT_AFFINITY, AUDIT_PASS 7.105e-15. Freeze
96654ddd719ab5ef43026a231226220e1a3de84c. Complete TRAIN-only
selection follows the packet frozen before E1689 access.
799/1,815 strict-novel positions span 41/45 groups. Earlier edited
donors can reach 42/144 targets in 17/28 groups.

| Strict-novel score gain | ZL | IT |
| --- | --- | --- |
| PAIR minus FREQ | +.02246 [.00521,.04704] | +.03984 [.02282,.06075] |
| PAIR minus UNIFORM | +.01337 [−.00493,.03419] | +.01812 [−.01241,.04690] |
| PAIR minus NO_EDIT | +.04364 [−.00821,.12295] | +.09692 [.05484,.14255] |

Gains are equal-physical-group bits per strict-novel word with
descriptive paired group intervals. Strict novel excludes both the
off-fold stock and words previously observed on the same page.
PAIR beats FREQ by the frozen comparison. It misses the conjunction
against UNIFORM and NO_EDIT.

All four laws make identical generated membership decisions in
each replicate. Their novelty rates are 297.778/274.616 per 1,000
against observed 329.435/301.847. PAIR predicts adjacent one-edit
rates 31.514/19.115 against 32.044/31.457, and repeat rates
147.495/220.070 against 176.189/235.328. No joint panel passes.
Equal support isolates a probability effect from the literal edit
graph. It gives no reading direction, historical substitution,
physical alphabet, language or meaning.

Two exact derived E008 TRAIN passes closed. Producer 41.61 s,
auditor 40.96 s, under 277 MB. All 392 generation hashes and their
matched novelty streams were audited. No protected, raw, images,
outside access, prior result payload or native retry.
