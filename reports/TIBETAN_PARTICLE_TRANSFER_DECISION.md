# A head spelling predicts a different particle family in the Old Tibetan Chronicle

**The final unit of the preceding written syllable predicted 90 of 99 held particle onsets.** The strongest position or frequency comparator predicted 40, and the penultimate-unit comparator predicted 39. All three written classes contributed correct answers. The separate Paris Annals fragment supplies only one outcome class. It gives no independent three-way replication.

## What the edition can grade

OTDO identifies Pt 1287 as the 536-line Chronicle scroll with its ending missing. Annals version I was once a single roll; Pt 1288 and IOL Tib J 750 are now separate parts, with line 53 cut between them. The pinned Paris HTML supplies numbered lines 1-52. The full catalogue's 307 lines would overstate the enrolled material. Our sources are the lineated scholarly transliterations, used for local research under the existing E2380 source record. Their Roman units and spaces are editorial observations. [OTDO Chronicle](https://otdo.aa-ken.jp/archives?p=Pt_1287) · [OTDO Annals](https://otdo.aa-ken.jp/archives?p=Pt_1288) · [Exact source digests and original vowel result](E2380_SINGLE_WRITTEN_NUCLEUS_DECISION.md)

The historical pairing is real. Tibetan genitive gi/gyi/kyi has corresponding agentive or instrumental forms gis/gyis/kyis. The conventional choice depends on the preceding ending. Historical writers varied. Dotson documents a strong preference for gyi/gyis even after g/ng in Annals version I and fused spellings where gi might be expected separately. Eighth- and ninth-century writing also varies after d/b/s. The text of an entry, the composition and a surviving copy have different dates. The annals record events beginning in the seventh century; the extant copies have been dated approximately to the mid-ninth century. The Chronicle has been placed in the mid-ninth century, with compilation dating debated. Neither attribution dates a particular spelling precisely. The enrolled HTML labels lines, variants and editorial interventions but supplies no independent syntactic grade for each token. This test therefore grades exact written onset classes. [Dotson, introductory study, pp. 75-76](https://austriaca.at/0xc1aa5572%200x00223ce7.pdf#page=69) · [Historical orthographic comparison](https://www.degruyterbrill.com/document/doi/10.1515/9783111569550-009/pdf#page=12) · [Manuscript dating and grammatical norms, pp. 25-29](https://www.istb.univie.ac.at/uploads/wstb/WSTB_89.pdf) · [Hazod on the Chronicle](https://himalaya.socanth.cam.ac.uk/collections/journals/ret/pdf/ret_47.pdf#page=5)

## Predictions

The fixed eight consecutive Chronicle blocks contained 67 lines each. The odd blocks supplied 128 separate genitive-form sites. Five lacked an intact head, 38 had a head spelling present in the held targets, and the four-syllable flanking-formula screen removed zero further cases. The remaining 85 training sites had 61 distinct preceding syllables. Repeated formulae with different flanks and morphological relationships between distinct head spellings remain possible. The four even blocks supplied 36, 26, 17 and 20 ergative-form sites, respectively. The learned map used only earlier material. It received neither a target-length clue nor a translation. Calls were serialized before grading. E2380 had already used these documents with vowels as its endpoint. [Rules fixed before tabulation](TIBETAN_PARTICLE_TRANSFER_RULES.md) · [Adapter, learner and controls](../tools/tibetan_particle_transfer.py)

| Document and exact grade | Correct | Wrong | Abstaining |
|---|---:|---:|---:|
| Chronicle, gis | 35 | 1 | 3 |
| Chronicle, gyis | 16 | 2 | 0 |
| Chronicle, kyis | 39 | 1 | 2 |
| Chronicle, overall majority | 40 | 54 | 5 |
| Chronicle, position/frequency | 40 | 54 | 5 |
| Chronicle, penultimate unit | 39 | 47 | 13 |
| Paris Annals, gyis | 7 | 2 | 0 |
| Paris Annals, overall majority or position/frequency | 0 | 9 | 0 |
| Paris Annals, penultimate unit | 8 | 1 | 0 |

All 99 Chronicle cases enter the occurrence denominator. On the 59 distinct assessable held head spellings, equal-head accuracy was 95.8% for the coda, 48.3% for position or majority and 44.9% for the penultimate unit. No one of 1,999 within-block and position-bin permutations of the exact outcome margins reached 90 correct (plus-one reference 0.0005). The Annals had nine gyis on just three heads. Equal-head coda accuracy was 33.3%, and every permutation had the same labels. The result on the Chronicle is positive spelling transfer within one work. All per-class comparator counts, omissions and fit exceptions

The complete Chronicle spelling census gives gi/gyi/kyi = 76/64/96 and gis/gyis/kyis = 54/57/85. The Paris file gives 0/21/1 and 0/9/0. There were 226 and 51 masked editorial placeholders, respectively, and 30 and 4 additional strings ending in a listed spelling that might include a fused form. A suffix match cannot establish fusion. Unknown lacuna contents have no finite particle census here. Of the enrolled held forms, 27 and 4 had reversed-vowel notation normalized under the frozen rule. We retained the final and penultimate units of each preceding written syllable under the same transliteration inventory.

## Why the boundary remains open

A generator can simply look up the training coda and copy its modal onset into the next template. Without any grammatical distinction this produced 94/94 correct wherever the Chronicle coda call existed; the five missing heads remained unresolved. A one-unit change in where an invisible division is drawn need not change the prediction. For a written sequence H-c-m-v, the predictor sees H-c and must forecast m. Assigning m to the end of the left unit, instead of the start of the right one, changes the parse and leaves these observations and the hidden answer identical. Exposing m as the new coda would hand the comparator its answer. The historical spaces supply the addresses used here. A positive forecast by itself cannot place a missing space in another script. E2286 tested an adjacent-word final sign for a different manuscript prediction. No manuscript classes, registration or scores follow.
