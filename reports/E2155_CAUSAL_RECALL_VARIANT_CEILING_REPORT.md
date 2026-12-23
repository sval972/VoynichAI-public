# E2155 — Known substitutions beyond causal exact recall remain unresolved

## In plain language

We gave a recall-only rule every earlier retained
word from the same manuscript page, including the
first word on each line. We also allowed earlier
words from a second transcription at aligned
locations. For each earlier anchor, we identified
one-sign variants that the model already knew from
training but that remained unavailable in that
page's observed past.

Copying any earlier spelling exactly cannot produce
one of those unavailable forms. For a fresh spelling,
we gave the rule the more favorable prediction from
its two fitted profiles. The observed rate was above
that upper prediction in both transcriptions, but
the difference was unstable across groups. The
primary test remains open in both. Next assess a
different prediction from Stolfi's documented
grammar by changing one precise production choice.

## Frozen evidence

**OPEN_OR_MIXED**, both primary cells OPEN, all
registered support gates pass. The model and
candidate selection use only the recorded prefix
at each slot. The sole population consists of
fitting-known anchors with at least one fitting-known
one-codepoint variant of the same width and q/y flags.
Empty available-complement sets remain exact zeros.
Rates in the last three columns are per 1,000
trials at equal physical-group weights.

| Readout | Events / trials | Nonempty sets | Observed | Upper forecast | Excess [fixed-fit range] |
| --- | --- | --- | --- | --- | --- |
| ZL ALTERNATE_DONORS | 31 / 3465 | 3437 | 17.500 | 9.635 | 7.865 [-2.122, 22.926] OPEN |
| ZL NATIVE_DONORS | 31 / 3465 | 3438 | 17.500 | 9.681 | 7.819 [-2.533, 22.030] OPEN |
| ZL UNFILTERED_REPLAY | 52 / 3465 | 3465 | 22.669 | 10.187 | 12.482 [-0.221, 29.037] OPEN |
| IT ALTERNATE_DONORS | 73 / 9788 | 9751 | 17.027 | 8.699 | 8.328 [-0.033, 21.037] OPEN |
| IT NATIVE_DONORS | 73 / 9788 | 9754 | 17.027 | 8.718 | 8.308 [-0.346, 21.655] OPEN |
| IT UNFILTERED_REPLAY | 151 / 9788 | 9788 | 24.544 | 10.356 | 14.188 [4.988, 27.166] POSITIVE |

The primary deletion ranges are [2.392, 8.495]
for ZL and [3.139, 8.836] for IT. Both fall below
the required five per thousand, in addition to the
intervals crossing zero. Neither view rejects the
declared family or meets practical equivalence.
The independent fresh marginal leaves a positive
gap in IT and an open gap in ZL at the same primary
events. Arbitrary fresh-profile selection weakens
the IT evidence.

The alternate donor inventory gives 584 aligned and
95 different-count matched lines in each view.
The two role tapes retain 3 and 896 unmatched lines
respectively. This inventory removes 86/105 candidate
opportunities from the native-only event sets, leaving
the same 31/73 observed events. Unmatched alternate-only
lines and same-line ordinal ambiguities remain outside
the allowed donors. The encoded order is a recorded
sequence, not established composition chronology.

The unfiltered replay reproduces E2154 counts and
point estimates exactly. Its ZL upper range straddles
zero with the independently registered resampling
seed, while E2154's corresponding lower endpoint was
slightly positive. This is sensitivity of a near-zero
endpoint, with unchanged observations and fitted
ceiling. It leaves E2154's exact repeat primary intact.
There is no independently supported breakthrough,
historical mechanism or reading.

## Verification and closure

Freeze `c60c1984ff59c53f12657f0024c9a47e1c181018`. Two exact strict E008 and two
E1142 TRAIN annotation passes consumed and closed.
Producer 24.501 s, auditor 27.057 s, peak 163,524,608
bytes, decoded result 1,710,700 bytes. Maximum audit
delta 1.7764e−15. Separate output verification
checks both hashes, source and join receipts, complete
prefix ledgers, rates and deletions, and E2154 replay.
Both full invented phases, width and finite mixture
controls, earlier-versus-current ordinal Boolean
checks, preflight and 84 regressions pass. No native
failure, rerun, protected, raw, historical, image
or outside access.

[Protocol](../experiments/E2155_CAUSAL_RECALL_VARIANT_CEILING_PROTOCOL.md) |
Closure |
[Earlier repeat ceiling](E2154_PROFILE_COUPLING_REPEAT_CEILING_REPORT.md)
