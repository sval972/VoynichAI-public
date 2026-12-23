# E2010 — The IT two-spelling obstruction survives canonical sign units

## In plain language

Two different transcriptions of Voynich offer a way to
count changes between words. The typed spelling can
encode a single documented sign with several characters.
We held actual words, fitted probabilities, line positions
and eligible pairs fixed and changed how we counted one
edit. Using the documented sign units strengthened the
excess over the two-spelling model's limit in both readings.
The limit is decisively exceeded in IT under either
definition. ZL's estimate is larger under the unit
definition, with too much uncertainty to exclude the
model. This tests how the result depends on a coding
choice. The units are reversible representations of the
transcription, with no physical or phonetic verdict.

## Evidence

Both graphs use the original complete strict TRAIN
rosters and packed role probabilities. Every typed
word has a unique stored canonical unit sequence within
each view. There are 1,923 ZL types with 37 units and
3,744 IT types with 47 units. Each pair's exact identity and
expected equality mass are invariant. Of 30,633 and
220,169 cross-role opportunities, 403 and 2,341 change
their observed classification as a near match. The 403
ZL changes split into 52 typed-only and 351 canonical-only.
IT has 187 typed-only and 2,154 canonical-only.
There are 1,068 and 6,403 observed near matches in common.
These changes reach 23 and 38 physical groups.

| Excess beyond favorable cap | ZL mean [interval] | IT mean [interval] |
|---|---:|---:|
| Typed-character relation | +3.937 [−13.012,+17.680] | +10.564 [+5.910,+15.158] |
| Canonical-unit relation | +15.636 [−2.519,+32.392] | +22.500 [+15.650,+32.208] |
| Canonical minus typed | +11.698 [+4.313,+21.711] | +11.935 [+6.200,+19.665] |

Rates are per thousand opportunities with equal
physical-group weights. Both favorable two-form caps are
zero in every contributing group. Both increases clear
the one-per-thousand practical margin and all deletions.
Canonical IT's deletion range is [+18.705,+23.549].
Canonical ZL's deletion range is positive, with the
paired group interval still crossing zero. The joint
verdict is ATOMIC_IT_EXCLUDED. The typed points reproduce
E1997, whose original result and uncertainty remain.

## Verification and next decision

The independent graphs, matched role counts and integer
scores produce byte-identical outputs. Final verification
computes all numerators and group changes from the new
records. Both exact E008 TRAIN passes close at
`1a9a8930a97ea17e4d7f8faa1faff07554f75e9b`.
The phases took 111.45 and 125.16 seconds, below 105 MiB.
No protected, raw, image, outside or earlier source result
body was opened. No verification input reread or retry.

Next bound the result over arbitrary assignments of the
near relation on pairs where the two graphs disagree.
Keep their shared edges fixed and choose disputed edges
in the way most favorable to the two-spelling model at
each page parity. This is a stricter robustness test than
checking the two graphs separately. The current finding
adds a scoped structural constraint. It does not meet the
independent intermediate-breakthrough standard.

[Protocol](../experiments/E2010_CANONICAL_UNIT_EDIT_CAPACITY_PROTOCOL.md) |
Closure
