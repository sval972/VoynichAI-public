# E1717 — The clock improves full-word forecasts when the baseline scaffold is retained

## In plain language

We changed the two parts of the spelling model separately.
One part chooses the letters surrounding an i run. The other
chooses its length. Keeping the baseline surrounding spelling
and using the two-phase clock improves full-word forecasts
in both transcriptions. Replacing the surrounding spelling
causes most of the earlier loss, especially for unfamiliar
words with an i run.

The clock also reproduces the two duration rates without being
told which positions have an i run. Complete-word unfamiliarity
still misses the generated checks. Next test the frozen score
and factor distinction on the already-authorized reused pages.

## Frozen evidence

SCAFFOLD_LIMITED_CLOCK_RECOVERY, AUDIT_PASS 1.421e−14.
All supports pass. All models share exact class mass, every
outside-class word probability and the same page-memory rule.
The table gives equal-group proper complete-word bits and
paired ranges.

| Witness | Panel | Words | CLOCK_ONLY − BASE | CLOCK_ONLY − BOTH |
| --- | --- | ---: | --- | --- |
| ZL | CLASS | 910 | +0.50901 [0.21127,0.91918] | +1.52970 [0.98490,2.08605] |
| ZL | FULL | 5,000 | +0.06137 [0.03842,0.08542] | +0.31981 [0.19219,0.44142] |
| ZL | NOVEL | 1,300 | +0.10016 [0.03480,0.16352] | +1.10356 [0.70474,1.56525] |
| ZL | NOVEL_CLASS | 253 | +0.84271 [0.31925,1.47123] | +6.09711 [4.36270,7.97320] |
| IT | CLASS | 2,297 | +0.25386 [0.14026,0.36924] | +1.27767 [0.84291,1.73465] |
| IT | FULL | 12,676 | +0.04538 [0.02260,0.07324] | +0.24933 [0.16487,0.34339] |
| IT | NOVEL | 2,557 | +0.05526 [0.02622,0.08510] | +1.08325 [0.77701,1.40529] |
| IT | NOVEL_CLASS | 484 | +0.52395 [0.25845,0.79711] | +6.46949 [5.03244,7.81862] |

The finite empirical and exact geometric baseline terms recover
the direct probability for every observed class word. The next
table isolates the fresh branch on novel-class words. Its two
log-ratio factors sum to BOTH minus BASE before the common
history mixture.

| Witness | Clock factor | Scaffold factor | Both factors |
| --- | --- | --- | --- |
| ZL | +0.85148 [0.34575,1.47862] | -6.12116 [-7.94026,-4.29757] | -5.26968 [-7.43444,-3.10568] |
| IT | +0.52775 [0.25770,0.80595] | -6.49815 [-7.85459,-5.14069] | -5.97041 [-7.45471,-4.53347] |

The native class rates are .17596 and .17738. Every model
shares an identical generated class path in each of 39 draws.
CLOCK_ONLY median S2/S3 is .71994/.02332 in ZL and
.73475/.03579 in IT, with both checks passing. No law passes
all seven generated metrics. CLOCK_ONLY misses complete-word
novelty in both views and the IT mean-width range.

This separates a useful duration component from one inadequate
scaffold law. The observed layout and page order remain supplied.
No physical unit, language, meaning or certified intermediate
breakthrough. Two exact derived TRAIN passes closed, under 24
seconds and 116 MB. No raw, images, protected, outside material,
old result payload or retry.
[Protocol](../experiments/E1717_RUN_SCAFFOLD_FACTOR_SWAP_PROTOCOL.md)
and closure.
