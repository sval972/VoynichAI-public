# Two verifiable phase breaks in Proba's Cento

**Question.** Would cycling three signs for the Latin letter **e** before copying Virgil's fragments sometimes give a different next sign than cycling through Proba's assembled poem? Yes. Two joins support that distinction even when the initial phase is unknown. Both can be checked from a single Virgilian line or two adjacent lines, so neither depends on counting from the start of the epic.

**What the editor located.** I checked the fragment bars, source apparatus and variant apparatus in the Toronto scan of Schenkl, *CSEL* 16.1 (1888), pp. 592–594, against the Leipzig digital edition. Lines 380–414 have 22 internal bars and 34 line edges, hence 56 candidate edges between 57 pieces. In the first cited donor reading, three line edges continue the same source passage (386/387, 406/407 and 413/414). The remaining 53 are assembly joins in that reading. At 390/391 the alternative attribution would instead continue the donor passage. The source editor established the fragment locations independently of this calculation. [Printed page 592](https://archive.org/details/corpusscriptorum16stuoft/page/n599/mode/1up) · [Page 593](https://archive.org/details/corpusscriptorum16stuoft/page/n600/mode/1up) · [Page 594](https://archive.org/details/corpusscriptorum16stuoft/page/n601/mode/1up) · [Digital edition](https://github.com/OpenGreekAndLatin/csel-dev/blob/master/data/stoa0234f/stoa001/stoa0234f.stoa001.opp-lat1.xml)

| Opportunity | Local verification |
|---|---|
| Across Proba 385/386, *Aeneid* VII.813 | The assembled poem moves from the last e of *euntem* to the e of *turbaque*. They are the fifth and first e within that same Virgil line. The source advances −4, equivalent to +2 modulo three. The assembled poem advances +1. |
| Inside Proba 408, *Aeneid* VII.100/101 | From the e of *pedibus* to the first e of *uertique*, the source advances five e positions, equivalent to +2. The assembled poem advances +1. The alternative *uidebunt* comes after that anchor. |
| Ordinary continuation at 413/414, *Aeneid* IV.238/239 | The e in *parere* nearest the boundary is followed by the e of *imperio* in both sequences. Both advance +1. |

**Complete denominator.** The edited-text column below uses one stated source per fragment, the pinned Greenough sequence including bracketed verses, and a single continuous cycle per work. Across different works the source-phase relation is unspecified. An e acquired, lost or absent from an endpoint can also make that edge unassessable. The conservative column withholds a whole fragment for an unresolved variant or attribution and flags uncertain intervening donor text. Its two positive examples are a certified minimum. Some of its abstentions could be resolved by finer textual criticism.

| Scope | Edges | Different, first citation | Same, first citation | Different works / unresolved anchor | Different under conservative check |
|---|---:|---:|---:|---:|---:|
| Inside a verse | 22 | 8 | 5 | 4 / 5 | 1 |
| Between verses | 34 | 15 | 7 | 7 / 5 | 1 |
| All edges | 56 | 23 | 12 | 11 / 10 | 2 |
| Same Virgil book or eclogue only (subset) | 10 | 5 | 2 | 0 / 3 | 2 |

Across all 56, the conservative check records two differences, one same-order transition and 53 abstentions. Forty edges touch a fragment with a variant or competing attribution, eight span an editorial flag, four cross works and one has no usable e anchor. Among the first-citation 53 assembly joins, 23 differ, 10 agree and 20 are unresolved. The 23 is conditional on the pinned readings. For instance, Schenkl offers eight possible positions for the opening of 395, and the comparable *Eclogues* 5.49 line at 391/392 is bracketed by Greenough. The machine-readable ledger preserves the source alternatives and all 56 edges. [Rules](PROBA_380_414_PHASE_RULE.md) · Ledger · [Counting code](../tools/proba_cycle_joins.py)

**Decision.** These two locations can serve as positive controls for distinguishing the two encoding orders on a text with known donor coordinates. This single edited poem supplies no estimate of a copying rate and no independently located copied join in the Voynich manuscript.
