# E1884 - Fixed word ends leave a ZL interior-order gain

## In plain language

We compared recorded unfamiliar body words with alternatives made
by swapping just two adjacent interior signs. Both candidates
have the same first two and last two signs, width and sign counts.
The task was to choose the recorded order. All forecasts were
trained on other manuscript groups without synthetic examples.

The usual fragment orientation improved the choice over plain
spelling and over swapped fragments in ZL. In IT the estimated
gains were positive and uncertain. This means the strong broader
orientation result carries into this interior-order challenge in
ZL, while the joint claim remains open. Next check whether the
stronger mixed spelling forecast can reproduce similar neighbors
and repeats when it generates all noninitial words of a line.

## Frozen evidence

**FIXED_OUTER_ORDER_OPEN**. Both views meet support. The task
retains 637 pairs in 40 ZL groups and 1,313 in 43 IT groups.
Scores are equal-group bits per matched assignment with 2,000
group draws. Every matched pair has a proper-edge width option.

| Contrast | ZL [range] | IT [range] |
|---|---:|---:|
| NORMAL minus BASE | +.25234 [.11281,.42638] | +.05284 [-.00107,.10031] |
| NORMAL minus SWAP | +.24867 [.10597,.41708] | +.04919 [-.00252,.09787] |
| NORMAL minus chance | +.79118 [.71068,.86275] | +.74885 [.65362,.82682] |
| NORMAL minus POOL | +.02070 [-.01529,.06265] | -.00796 [-.04891,.02027] |

ZL clears every required deletion and resample criterion. IT
clears the chance comparison only. BASE chooses the recorded
word with accuracy .89215/.90637 and NORMAL .93177/.92821.
Ties receive half credit. There are 299/528 shorter words,
37/73 with no unequal middle pair, and 13/20 with all possible
foils already observed. Those dispositions are excluded as frozen.

The challenge fixes the ends and sign inventory and changes
one adjacent pair. An unattested alternative need not be
historically impossible. The result supplies evidence of
order within selected words, with no inferred cut or meaning.

## Audit and closure

Independent AUDIT_PASS, maximum difference 1.78e-15.
Producer 24.8 seconds and auditor 29.3. Both exact E008
TRAIN passes closed. No raw, protected, historical, image
or outside access.
[Protocol](../experiments/E1884_FIXED_OUTER_INTERIOR_ORDER_PROTOCOL.md)
and closure.
