_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E160: Four fitting sources acquired and independently qualified

2026-10-03. Registered [protocol](../experiments/E160_broader_fit_sources_protocol_v1.md); [summary](../results/E160/v1/summary.json); independent validation.

All eight exact archive members were acquired through the frozen 16-request route. Their local headers, filenames, compression sizes, decoded sizes, CRCs, deflate endings, response ranges and checksums pass independent checks. The four linked image/XML frames match. Acquisition and qualification took 50.84 seconds, producing 23.74 MB of artifacts. No model was fitted and no calibration, final, author-test or new native data was exposed.

The registered data-readiness prediction **fails**: two sources have eight qualified rows, below the required ten. This threshold is not changed after seeing the result. Acquisition itself completed; there was no source substitution or label repair.

| FIT source | Exact documentary key | Source lines | Qualified rows | Reference characters | Positive mask overlap pairs |
|---|---|---:|---:|---:|---:|
| fit01 | BnF héb. 1 | 84 | 47 | 749 | 81 |
| fit02 | BnF héb. 102 | 52 | 8 | 225 | 50 |
| fit03 | BnF héb. 103 | 42 | 29 | 589 | 39 |
| fit04 | BnF héb. 104 | 16 | 8 | 253 | 14 |
| Total | Four catalogue groups | 194 | 92 | 1,816 | 184 |

## Interpretation and limits

**Observation:** all 194 source polygons pass the frozen simple/contained geometry checks. Only 92 complete line exports satisfy the unchanged character/editorial rules and CTC feasibility constraints; 102 whole rows remain excluded, with their raw labels and reasons retained. The four per-source counts are 47, 8, 29, 8. None of the eligible lines required a character, coordinate or source version change.

**Observation:** supplied masks overlap. Across the four distinct frames there are 200,989 pixels covered by more than one mask and 184 positive mask pairs; maximum within-frame coverage is two. There are 195 baseline vertices outside their supplied contour. These measurements describe annotation support, not automatic proof of bad transcription or grounds for polygon repair. Baseline segments were not tested.

**Inference:** the cohort is usable for a qualified, training-only engineering experiment with unequal group sizes, but it does not meet the original stronger source-volume gate. A balanced sampler can avoid letting the 47-row source dominate the eight-row sources; its definition and any weaker continuation criteria must be separately registered. This would be an adaptive continuation following a failed gate, not a retrospectively successful E160.


Documentary keys are catalogue proxies; separate scribes, aliases, incidental literature exposure, historical export/allograph policy and rights clearance remain qualified or unknown. Polygon support is not physical glyph truth. Original author train labels are preserved. The E159 initial closure ledger remains immutable; the separate E160 exposure record documents the four FIT acquisitions.

## Verification and preservation

73 scientific fixtures pass, including an independently reconstructed qualification fixture. Independent DOM/raw-span checks, exact rational geometry, pixel-center masks and scalar feature reconstruction verify all 194 masks and 92 feature arrays. Maximum feature difference is 1.11e-16, within the previously established 5e-15 reduction-order tolerance. All eight original members and 9,946 prior sealed artifact paths pass verification; the broader integrity audit also checked LR001 cache paths.

Before acquisition, the integrity audit found four completely zero-filled sealed files. Their damaged bytes were saved in audit directory. Each committed replacement was checked against the original sealed SHA before restoring it; recovery ledger records the exact restoration. The cause remains unknown. No source version or scientific result changed.

The initial registration fixture failure and later integrity failure remain in separate attempt directories. The initial fixture issue was a Windows image-handle cleanup failure; closing the raw image handle before raising a gate exception fixed it without changing scientific criteria. No preregistration or acquisition occurred during either failed attempt.

## Plain-language explanation

**Question:** Can we add several known Hebrew manuscripts to train and check the image reader, without choosing only easy pages after looking at them?

**Approach:** We chose four manuscripts earlier, froze the download and screening rules, then fetched the exact files. A second implementation checked the downloads, line outlines and numbers extracted from the pictures. Any line containing uncertain or unsupported transcription symbols stayed excluded as a whole.

**Finding:** We now have 92 usable lines across four manuscript pictures. However, two pictures provided only eight usable lines each, so the experiment failed its original minimum of ten per picture. The data are preserved and can still support a smaller, explicitly qualified training experiment.

**Limitation:** A supplied line outline can include neighboring writing, and a catalogue number does not prove a different scribe. These are known Hebrew examples for testing the machinery; they do not tell us that Voynich is Hebrew or decipher any Voynich text.

**Next step:** Register a balanced training experiment that gives the small manuscript groups fair representation and tests whether the model can reject letter-free backgrounds. Keep unseen calibration and final manuscripts closed until a model and evaluation are frozen.
