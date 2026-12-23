# The calibrated ending reader did not recover Voynich spelling assignments

## Plain-language account

The same reader that chose between Latin endings was given pairs of Voynich spellings. Within each pair, the words had the same body and differed only in their last sign. The reader knew the final signs of their preceding words and learned from different stems on other training leaves. No grammatical labels were supplied.

On all eligible lines, IT offered **397 choices** and the reader got **54.8%** correct. Its probability score was effectively equal to chance. FSG offered **947 choices** and accuracy was **44.9%**; its probability score was worse than equal odds. ZL offered just 56 choices, below the required 100. No reading passed. Excluding choices where an answer could simply repeat a neighboring final sign did not produce recovery.

| All eligible lines | Contributing physical groups | Choices / differing forecasts | Accuracy | Bits per choice over equal odds |
|---|---:|---:|---:|---:|
| ZL | 16 | 56 / 50 | 54.4% | −.012 |
| IT | 27 | 397 / 389 | 54.8% | +.001 |
| FSG | 40 | 947 / 926 | 44.9% | −.088 |

Across 646 common strict TRAIN locations, FSG had 170 choices and reached 53.9% with a negative probability gain. Neither EVA source had enough shared-line choices. The 646-line population includes eligible records regardless of Currier label. Earlier E2283 required unanimous known style and used 633.

The comparison leaves the manuscript's grammar open. The Latin reader benefited from a much larger training text, and the Gothic result was already unresolved. Words, sentence boundaries, alphabets, manuscript coverage and frequency of repeated stems differ. This study supplies no grammatical reading, no justified language ranking and no independently confirmed intermediate breakthrough. The exact ending reader is parked; neither protected EVA trial qualified.

## Next decision

Determine what detection power the known Latin effect would retain in samples with the same amount of surviving text, physical-group sizes, fold assignments and line breaks as the manuscript. A strong comparison should also identify which ending decisions remain exactly unchanged under a position-dependent substitution cipher. This distinguishes loss of observable evidence from loss due solely to a reversible renaming and a shorter sample. E2277's earlier layout test required the same hidden-name decisions under both layouts and lacked support. The new question concerns detection in known text after masking, without a requirement to recover the original set of pairs.

The independent count reconstruction matched all group files. Freeze 1292ca7acb80892b79000865e34cd8180cbe46fc. Summary SHA256 0b440247a698f7f4d76fb70a58a0a9ef13ac3e0a0023cef4e753e0016698bf7b. Eight new derived TRAIN admissions closed. [Protocol](../experiments/E2286_NATIVE_ENDING_AGREEMENT.md)
