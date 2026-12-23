# E1867 - A fusion forecast can help on intact known historical endings

## In plain language

A model that joins familiar words can detect a space deliberately
removed from a known edition. We asked whether it can also forecast
unfamiliar endings when we leave the edition's recorded spaces alone.
We used the same set of intact historical lines in both the abbreviated
and expanded forms, preserving the word readings in each.

The fusion model forecast novel endings better in the expanded form.
The abbreviated form gave an uncertain result. The study missed its
two-form decision, but the positive result in one form shows that this
type of score gain can appear without our missing-space intervention.
A high fusion score therefore needs separate evidence before it can
support an original boundary. The next Voynich comparison asks whether
complete familiar words forecast better than pieces taken from inside
longer familiar spellings.

## Frozen evidence

**KNOWN_INTACT_FUSION_OPEN**. Both forms meet support. There are 391
intact lines. The mask excludes 2,191 barrier lines and 1,298 lines
with multiple accepted runs. All outside-fold fits use 4,737 to
5,110 noninitial words. Equal page-event weighting and fixed 2,000
page resamples.

| Form | Novel finals / pages | Conditional FUSE minus BASE [range] | Forward FUSE minus BASE [range] | Forward minus conditional [range] |
|---|---:|---:|---:|---:|
| Abbreviated | 187 / 84 | +.40608 [-.04551,1.07603] | +.43942 [-.05632,1.19858] | +.03334 [-.00499,.08697] |
| Expanded | 170 / 82 | +.82784 [.07612,1.87941] | +.87571 [.08147,2.03904] | +.04787 [-.00638,.11830] |

Bits per novel final. Every deletion leaves the conditional gain
above .05 in both forms. The abbreviated lower endpoint crosses zero,
so the joint positive rule fails. Neither form supports the small
upper bound. On all finals the conditional gains are +.29308
[-.07100,.85571] and +.49200 [-.02392,1.32443]. Neither complete
all-final range excludes zero. The two main fusion rates are .0625
in each fold and form. The observed sequence rate is zero except in
one expanded fold. The common width model contributes exactly zero
to the conditional-FUSE contrast, so that gain is entirely in the
spelling forecast.

No spaces were deliberately removed. The E013 intact mask describes
the edition's accepted transcription, with its existing editorial
assumptions. The two forms share the same source and differ in
spellings. The evidence concerns the interpretation of the forecast at this
fixed historical scope.

## Audit and closure

Independent AUDIT_PASS, maximum difference 3.55e-15. Producer
13.2 seconds and auditor 12.0. Four exact E013 derived passes
closed. No raw edition, Voynich, images, protected or outside data.
[Protocol](../experiments/E1867_KNOWN_INTACT_FUSION_PROTOCOL.md) and
closure.
