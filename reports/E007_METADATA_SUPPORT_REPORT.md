_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E007: which metadata comparisons can our data support?

Internal research report, 2026-09-19. Training-only, prospectively specified support audit. No model was fitted in E007.

## Plain-language explanation

Before asking whether different writing hands follow different rules, we checked whether we have enough comparable material. We grouped passages by three labels: attributed writing hand, Currier A/B category, and illustration section. We then tried changing one label while keeping the other two the same. We counted separate physical leaves, not thousands of characters from the same leaf.

**None of the planned comparisons has enough folios on both sides under the rule we fixed beforehand.** For example, among herbal passages classified as Currier B, the eligible data give four folios attributed to hand 2 but only one attributed to hand 3. A contrast could describe these particular passages, but it would be a weak basis for attributing differences to the writer.

This is a useful restriction on our next step, not a failure of the project or evidence that the manuscript has no structure. Our earlier prediction improvements remain valid within their stated limits. The new result tells us that adding writer/section labels now would not establish which factor explains a difference.

The annotations agree wherever the five transcriptions cover the same locations. That does not make them five independent expert judgments: they can share standardized labels. We also preserved one code that is absent from the format specification instead of guessing its meaning.

Next we should examine how the typed symbols correspond to manuscript marks. A model can learn an artifact of transcription as readily as a feature of the original script. An auditable representation and fair comparisons of the same passages are therefore more valuable now than another round of model tuning. This audit supplies no word meanings or translation, and the main validation/test material remains unopened for outcome analysis.

## Design and source definitions

The [frozen protocol](../experiments/E007_metadata_protocol_v1.md) preceded the support tables. All five source transcriptions were audited on main-train loci. Token and codepoint counts use only the six existing ZL/IT eligibility policies, unchanged from E005/E006. The original 47 training folio groups and five development folds remain fixed.

The pinned [IVTFF specification](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf), version 2.0.2, table 6 and sections 5.8/6.3/6.8, distinguishes H (Davis hand attribution), C (Currier hand attribution), L (Currier A/B classification), and I (illustration category). I codes A/B/C/H/P/S/T/Z denote astronomical, biological, cosmological, herbal, pharmaceutical, marginal-stars, text-only and zodiac categories. These are annotations, not established language or semantic identities. Page declarations reset scope; an @ declaration permits later text tags. H and C must not be substituted for one another.

For each eligible view we retained all 80 documented H×L×I combinations plus combinations involving an observed unknown state. We enumerated all 480 pairs varying exactly one label. A pair passes only when **each arm has at least five exclusive physical-folio groups across at least three development folds**, after removing every folio shared by its two cells. This is a descriptive planning gate, not a power calculation or causal identification theorem. No residuals, p-values, label-dependent models or revised thresholds were examined.

## Annotation replay, coverage and documentation mismatch

Independent replay from original raw source lines matches the existing parser's complete page/effective dictionaries for all **11,039 training records**. No training locus contains an actual metadata override tag; synthetic tests cover reset/inheritance/clearing behavior. Every training page has one observed value per field, although several physical leaves span different page categories. The `f85_f86` foldout group also spans H=2 and H=4 in ZL/GC. No source metadata or transcription was corrected.

| Source | Training loci | Pages | Physical-folio groups | L missing loci | C missing loci | C undocumented loci |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CD | 914 | 56 | 28 | 0 | 0 | 0 |
| FG | 1,862 | 98 | 45 | 29 | 458 | 75 |
| GC | 2,799 | 114 | 47 | 578 | 1139 | 75 |
| IT | 2,647 | 113 | 47 | 578 | 1136 | 75 |
| ZL | 2,817 | 115 | 47 | 581 | 1142 | 75 |

H and I are known on every audited record. Neither unset nor undocumented H/L/I values occur; some L declarations are absent. These missing states remain separate from both A and B. In ZL, the 581 L-missing loci cover 21 pages in six physical groups; only 15–18 survive the existing analysis policies. Missingness in an analysis subset is not a corpus-wide prevalence estimate.

**C=Y occurs on f105r/f105v:** 75 loci within one physical group in each of FG, GC, IT and ZL. The pinned specification lists C values 1–5, X and Z, omitting Y. We classify Y as undocumented *relative to that version*, retain the literal value, and leave its interpretation unresolved. It is not evidence of a transcription mistake or a new writing hand. C is supplementary here, so this mismatch does not decide the H×L×I gate.

Across all ten source pairs, we checked **3,432 shared-page/field pairs and 69,328 shared-locus/field pairs**. There are zero page-declaration, effective-set or shared-locus code disagreements. Shared loci per pair range from 913 to 2,799. Agreement is conditional on coverage and can arise from common annotation standardization; it does not validate the handwriting attributions independently. Complete denominators and row comparisons are retained.

## Eligible support and comparisons

| View | Eligible loci | Folio groups | Tokens | EVA codepoints | L missing loci |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL|strict-v1 | 682 | 43 | 5,682 | 29,673 | 15 |
| ZL|uncertain-split-v1 | 1,216 | 45 | 11,044 | 55,277 | 18 |
| ZL|uncertain-join-v1 | 1,211 | 45 | 10,237 | 55,199 | 18 |
| IT|strict-v1 | 1,575 | 45 | 14,251 | 72,532 | 24 |

The two other IT policies reproduce its strict view exactly. They are not independent replications. All six views have 120 retained cells: 80 documented combinations plus 40 combinations with L missing. Twelve cells are occupied, including two with L missing; thus only 10 of the 80 documented combinations are occupied. No H=5 locus is present in the audited training data; this says nothing about holdout coverage.


The figure shows unique folio groups in each cell. Cells can share a folio, so summing cells overcounts independent support. The full machine-readable tables include all zero cells and fold/group identities. Figure rows include all documented H/L pairs and the observed H=4/L-missing pair; other missing-category rows are zero and retained in the tables.

**Zero of 480 comparisons passes in each view** (2,880 recorded checks, with correlated/repeated views). Eleven comparisons per view have at least one exclusive folio on each side. All eleven are shown below; every other candidate lacks an occupied arm after overlap removal. Counts are left/right exclusive physical groups, not loci. The comparison code before the semicolon is the changing field; the remaining fields are held fixed.

| Comparison | ZL strict | ZL split | ZL join | IT, all policies |
| --- | ---: | ---: | ---: | ---: |
| `H:2-3;L=B,I=H` | 4/1 | 4/1 | 4/1 | 4/1 |
| `L:A-B;H=3,I=S` | 1/6 | 1/6 | 1/6 | 1/6 |
| `I:H-P;H=1,L=A` | 19/3 | 20/4 | 20/4 | 20/4 |
| `I:H-T;H=1,L=A` | 19/1 | 20/1 | 20/1 | 20/1 |
| `I:P-T;H=1,L=A` | 3/1 | 4/1 | 4/1 | 4/1 |
| `I:B-C;H=2,L=B` | 4/1 | 4/1 | 4/1 | 4/1 |
| `I:B-H;H=2,L=B` | 4/4 | 4/4 | 4/4 | 4/4 |
| `I:B-T;H=2,L=B` | 3/1 | 3/1 | 3/1 | 3/1 |
| `I:C-H;H=2,L=B` | 1/4 | 1/4 | 1/4 | 1/4 |
| `I:H-T;H=2,L=B` | 4/2 | 4/2 | 4/2 | 4/2 |
| `I:H-S;H=3,L=B` | 1/6 | 1/6 | 1/6 | 1/6 |

Examples of the limitation:

- Hand 2 versus 3 within Currier B/herbal has 4 versus 1 folios, across 4 versus 1 folds.
- Currier A versus B within hand 3/marginal-stars has 1 versus 6 folios, across 1 versus 3 folds.
- Herbal versus pharmaceutical within hand 1/Currier A has 19 versus 3 folios in ZL strict (5 versus 3 folds), or 20 versus 4 in the other views (5 versus 4 folds).
- Biological versus herbal within hand 2/Currier B has 4 versus 4 folios, across 3 versus 4 folds.
- Biological versus text-only within hand 2/Currier B shares f76. Removing it from both arms leaves 3 versus 1 folios, across 2 versus 1 folds.

These fail the prospectively chosen minimum; we do not lower it to manufacture a passing comparison. They do not establish that all possible observational or predictive analyses are impossible. A different question would require a separately justified protocol and appropriately limited claims.

## Research decision

Do not proceed directly to causal metadata explanations, residual-stratum claims or a hand/section mixture search. The labels are too entangled and the smaller cells too sparse for this registered matched design. H008 remains untested, not rejected. Holdouts remain sealed; do not recruit their folios to fix development support after observing this result.

The [representation inventory](../literature/notes/E007_representation_inventory.md) distinguishes current EVA codepoints, native Currier/v101 views and STA1 detailed units. It specifies atomic parsing, version/rights provenance, round-trip tests and a loss ledger for any coarsening. No conversion or new transcription was ingested. The [E008 draft](../experiments/E008_design_brief.md) prioritizes this audit and primary units literature before a narrowly frozen matched-locus experiment. Differences in bits per differently defined unit are not directly comparable.

Independent image/boundary adjudication, comparable historical prediction benchmarks and a primary-literature novelty review remain unfinished. A research paper is still a future possibility; this is an internal methodological result about our current sample and workflow, not a decipherment or a claim of new historical knowledge.

## Verification, artifacts and reproduction

The numerical audit took **4.09 seconds** on local CPU. All **56 scientific tests** pass. An independent verifier reconstructs source/missingness tables, mixed groups, 16,392 eligibility records, all cells, all 2,880 comparisons, and every agreement record from saved inventories. Coverage agrees with E006; original parser, earlier protocols/code/results/report hashes are unchanged. No numerical protocol deviation, fitting, GPU, cloud provision or long-running job occurred.

- Machine-readable result and hashes
- [Verification record](../results/E007/v1/validation.json) and test log
- All comparison supports and source-agreement denominators
- Source coverage and mixed groups
- Metadata replay inventory and eligibility inventory
- Detailed page agreement and locus agreement
- Source-definition ledger

Run `python tools/run_metadata_audit.py --output results/E007/reproduction` into a new directory; existing directories are refused. `python tools/verify_metadata_audit.py` audits canonical v1 and preserves its initial validation files on repeats. `python tools/plot_metadata_audit.py` regenerates the explanatory figure. Full raw source files and processed corpus must be present locally; their expected hashes are pinned. All research artifacts remain in VoynichAI.
