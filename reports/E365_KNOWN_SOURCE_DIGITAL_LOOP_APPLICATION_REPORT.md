_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E365: fixed digital loop counts are not reliable reading-unit counts

Source/geometry retention and independent arithmetic pass G1/G2. Both real-image predictions FAIL: printed vowels do not each have one digital hole across all fixed settings, and the Paris word does not have four holes throughout. Its primary ALL_INK counts are4,40,2 at thresholds100,130,160. No setting is adopted for reading.

## Registered source measurements and complete outcomes

All six E358 printed-component ledgers were measured, retaining357components, every owner and all noise. Each component's exact mask was isolated in its tight bbox; every enclosed background hole was retained, including one-pixel holes. This is isolated-component topology, which excludes other foreground ink inside that bbox; it is not a claim about the complete physical sign. All23printed owners remain included. [Protocol](../experiments/E365_known_source_loop_application_protocol.md).

| Printed vowel | Primary holes at100 | At130 | At160 |
|---|---:|---:|---:|
|a|10|1|1|
|e|14|1|1|
|i|20|1|1|
|o|13|1|1|
|u|4|1|1|

The known vowels meet a one-hole count at130/160 but fail the registered all-settings prediction. Other printed forms and every4-neighbour sensitivity outcome remain in the full ledger. No after-result hole-size filter or threshold selection changes G3.

The historical word's approximate physical box comes exactly from the frozen E361 inventory: local[58,42,180,96] plus crop origin[1200,340] => original[1258,382,1380,436],122×54. It was not reshaped to match a desired word. No new source or image view occurred; the printed reference and physical target were already exposed. The word box is not a certified unit partition.

| Threshold | Connectivity | All foreground components | Small components | ALL_INK holes | AREA12 sensitivity holes |
|---|---:|---:|---:|---:|---:|
|100|8,primary|16|14|4|4|
|130|8,primary|7|4|40|40|
|160|8,primary|4|1|2|2|
|100|4,sensitivity|27|26|0|0|
|130|4,sensitivity|16|11|15|15|
|160|4,sensitivity|4|1|2|2|

Every foreground component, small-component index, mask membership/hash and hole's pixels/area/box remain retained. Primary counts use ALL_INK; the AREA12 mask is only the separately declared sensitivity. Neither word length nor a numerical count match certifies sign boundaries. [Full summary](../results/E365/v1/summary.json).

## Exploratory size diagnostic and interpretation

A clearly labelled post-outcome diagnostic sorts already-retained hole areas without new pixel processing, filtering or gate changes. At100 the word's four holes have areas3,3,1,1. At130 its40holes include28one-pixel holes; the largest have areas25and14. At160 the two remaining holes have areas20and11. This exposes strong scale/threshold sensitivity; it does not identify which space belongs to a letter or prove a particular noise process. Exploratory diagnostic.

The fixed loop-count calibration is closed. The occurrence of four tiny holes at100 is not a recovery of four physical letters, and higher-threshold printed success is not an adopted native method. Better source detail and explicitly qualified image features may be useful, but a count cannot replace a supported reading.

## Scientific audit and gates

Six source-coordinate fixtures pass, including translated ring membership, tiny-hole retention, invalid/empty component refusal and nonmutation. The prior E364 complete digital qualification remains a prerequisite. Independent component-mask reconstruction, scalar grayscale, row-run foreground components and direct original-border background holes match all357printed components,640total hole entries and406word-hole membership entries across12summary records. [Audit](../results/E365/v1/independent_validation.json).


## Plain-language explanation

**Question.** Do enclosed spaces inside ink shapes give us a stable character count on real historical images?

**Approach.** We used the thoroughly checked loop detector on every printed form and a fixed known-word crop, preserving all settings and tiny spaces.

**Findings.** The counts change sharply. The word's apparent four-loop match consists only of extremely small spaces; another setting produces40loops and another two.

**Limitations.** Small holes can reflect image texture or ink details rather than characters. Even a correct-looking count does not show that a word was read.

**Next step.** Seek an original institutional scan for a better known-source physical comparison. Keep this count method's failure, and do not transfer the favourable settings to Voynich.
