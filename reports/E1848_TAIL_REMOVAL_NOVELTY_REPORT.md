# E1848 — A two-sign ending does not fully localize final novelty

## In plain language

We took words that had an exactly width-matched body
word on the same line. For each, we checked novelty
using the whole word, after removing the last two
signs, and after removing the first two. Every version
had the same fitting budget and the same scored slots.

Removing the last two signs reduced the difference.
A positive final novelty gap still passed the rule in
both IT maps and in grouped ZL. Literal ZL remained
uncertain. Removing the first two signs also left a
positive gap. The study therefore leaves the joint
localization open. We will test the stronger whole-word
signal on the previously authorized reused EVA pages.

## Frozen evidence

**TAIL_NOVELTY_OPEN**. Every full baseline passes.
The matched samples are 146 ZL lines in 27 groups and
352 IT lines in 35 groups.

| View | Full gap | Prefix after removing last two [range] | Suffix after removing first two |
| --- | ---: | ---: | ---: |
| ZL EVA | +.2619 | +.1100 [−.0074,+.2158] | +.1609 |
| ZL STA1 | +.2619 | +.1049 [+.0422,+.1810] | +.1537 |
| IT EVA | +.2095 | +.1076 [+.0462,+.1646] | +.1583 |
| IT STA1 | +.2095 | +.1037 [+.0412,+.1701] | +.1691 |

Full minus prefix is positive in all point estimates
and passes the descriptive .025 contrast in both IT
views. Suffix minus prefix ranges all cross zero.
No prefix interval fits inside the equivalence margin.
The literal ZL range blocks the common persistence
decision. The test concerns the distribution of observed
prefixes and suffixes at fixed width and budget. It
does not establish underlying stems or a language.

## Audit and closure

AUDIT_PASS, maximum delta 1.12e-16. Both exact E008
TRAIN passes closed. No historical payload, protected,
raw, images or outside data. Freeze
e7fc3ede6bcee4224e6d7b45d2fb9abcf461d88d.
[Protocol](../experiments/E1848_TAIL_REMOVAL_NOVELTY_PROTOCOL.md)
and closure.
