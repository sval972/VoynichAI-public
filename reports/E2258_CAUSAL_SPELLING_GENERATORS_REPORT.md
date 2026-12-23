# E2258 | Productive edits reproduce one-letter neighbors while missing new words

## Plain-language account

A writer might alter an earlier word freely, or choose only changes licensed by a stable spelling dictionary. We trained both rules on the same groups of manuscript pages, gave them the same chance of repeating a word exactly, and asked them to predict complete words on other groups. They knew the next word's length. We also had each rule generate nineteen collections with its own earlier words as history.

The productive rule put the observed number of one-letter insertion/deletion pairs inside its generated range in both transcriptions. So did its counts of three related spellings in a line and exact repeats. The dictionary-restricted rule generated too few one-letter pairs in both transcriptions. On average, however, the two rules predicted actual words within the prespecified practical tie band in both readings. The productive rule generated far too few spellings absent from its training vocabulary. This gives a concrete way to reproduce a local pattern while still failing to explain the vocabulary of the same pages.

The layout and individual word lengths were supplied. The two readings describe the same manuscript and these TRAIN pages have informed many previous studies. Neither a language, a historical copying practice nor a translation follows. No independently certified intermediate breakthrough. The next question is whether switching between this productive editor and an earlier page-profile generator, which errs in the opposite direction on vocabulary novelty, could meet several observed rates simultaneously.

## Forecast evidence

| Equal-group difference, bits per word | ZL | IT |
|---|---:|---:|
| Dictionary minus productive, all | −0.00034 [−0.01379, +0.01497], parity | −0.00797 [−0.01981, +0.00271], parity |
| Productive minus return-only, all | +0.00655 [−0.00408, +0.01861], parity | +0.01353 [+0.00301, +0.02475], open |
| Dictionary minus productive, previously unfamiliar | −0.00259 [−0.01619, +0.00988], parity | −0.03302 [−0.07087, −0.00404], loss |
| Words with differing rival forecasts / groups | 2,373 / 43 | 5,868 / 44 |
| All scored words / physical groups | 5,000 / 43 | 12,676 / 45 |

Both variant channels exceeded return-only on the IT differential panel. Both contrasts remained open on that panel in ZL. Conditioning on where rival scores differ is descriptive. The per-group fixed-fit ranges omit fitting and campaign-selection variation. The joint registered decision is OPEN_OR_MIXED.

## Generation evidence

| Quantity, equal-group mean | ZL observed / productive range | IT observed / productive range |
|---|---|---|
| Fraction unfamiliar | .33132 / .14225–.17412 | .25520 / .11399–.13019 |
| Fraction of pairs identical | .00928 / .00567–.01398 | .00984 / .00815–.01121 |
| Fraction of pairs one insertion/deletion apart | .02015 / .01288–.02200 | .01972 / .01486–.02087 |
| Three-form paths per record | .02737 / .01507–.06914 | .07262 / .04670–.10876 |

The dictionary model's upper one-letter pair rates were .01950 and .01804, the return-only model's .01485 and .01620. Every model missed unfamiliarity in both readings. Nineteen cohorts give finite ranges for specific generators. The complete counts, rates, model fits, omissions and trajectories remain in results/E2258.

## Verification and closure

Freeze 010a3b4bcdf2a2a265d6ac655d42e0a54222b7eb. Independent observed probabilities agreed within 1.82e-12 and every rounded held trajectory digest matched. Both phases generated the same 5,016 group collections, decoded SHA256 557f797318e754936fc5d02bbc2279fa7f2736f87f433bc22af65e260fa682c6. Output-only exhaustive pair and triple counting reproduced every synthetic count and denominator checked. Producer and auditor elapsed times were 21.8 and 23.5 seconds respectively. Original producer SHA256 fb6691e6c85500e36064b183abd1dd710d21a6c29de7453301a6dc760179b160. Each phase used one derived E008 admission and the two original layout metadata admissions. Both phases are closed. No protected data entered.
