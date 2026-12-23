# One fixed dictionary cannot unite nine in ten local insertion pairs

## Plain-language account

Suppose that each spelling in the manuscript always stands for a single dictionary form, and that its written and dictionary forms can differ by one inserted or missing letter. How often could two words in the same record that already differ by one letter represent the same form? We gave the dictionary access to every eligible training example and even allowed dictionary forms that never appear in the text. Some assignments still contradict one another. At least 82 of 371 local pairs in one transcription and 84 of 390 in the other must go to different forms. In both readings, the conclusion survived removing any one physical group.

This rules out using this particular rule to explain nine in ten such pairs. It leaves room for the rule to explain a substantial fraction. Words can also be related by changes outside this rule or by meaning alone. There are no known headwords for these manuscript examples. The next question is whether previously evaluated validation groups show a similar incompatibility.

## Measurement and certificates

| Reading | Pair occurrences | Different edges / spellings | Groups contributing | Minimum losses bracket | Maximum possible coverage bracket |
|---|---:|---:|---:|---:|---:|
| ZL EVA | 371 | 168 / 203 | 36 of 43 | 82 to 92 | 75.20% to 77.90% |
| IT EVA | 390 | 168 / 205 | 36 of 43 | 84 to 96 | 75.38% to 78.46% |

The lower loss endpoint is a proof that every dictionary leaves at least that many pairs uncovered. The upper loss endpoint is attained by an explicit dictionary, whose table is saved with identity as the default. The true optimum can lie between them. The unrestricted pair-specific assignment covers 100% by construction. It has no type-level consistency or independent semantic support.

The graph links distinct spellings in each noninitial record tail when one insertion connects them. Repeated occurrences contribute weight. The denominator pools pair occurrences over the same 679 matched locations in each reading, preserving 43 physical groups and original exclusions. A chain of three links on four distinct spellings forces a conflict because no single spelling can be an endpoint of all three links. Each witness had four components requiring bounds, the largest with 21 edges. Seven ZL and eight IT components had exact nontrivial searches. The remaining 37 in each reading already had a common center. Each group omission received its own favorable dictionary. Lower loss fractions over the 43 omissions were 20.80% to 22.47% ZL and 20.44% to 21.93% IT. Every one exceeded the preregistered 10% threshold. These are finite-data sensitivity ranges.

## Verification and limits

Freeze c52cc25986cb97bd6369fe0659534e950f448091. Independent counting by word-type multiplicity and by occurrence-pair enumeration agreed. Small components passed both exact graph checks and large-component proofs respected each edge's weight. The producer, auditor and emitted-copy checker agreed byte for byte. They ran in 1.29, 2.08 and 1.35 seconds. Results, assignments, charges, group omissions and the compact parameter table reside in results/E2246. Two original TRAIN reads and six metadata decodes are closed. The output checker and two reporting projections reused new copies. All unused recovery passes retired.

The two transcriptions describe the same manuscript, training selection is adaptive and the same-record test concerns a minority of all spelling pairs. The result neither measures a real lemma-sharing rate nor favors a particular language. The annotated Latin control and its lemma labels are separate evidence. This is a reproducible conditional mechanism exclusion on TRAIN, below the threshold for an independently established intermediate breakthrough.
