# Additional development sheets do not separate hand from section

**Zero four-cell crossings on TRAIN; zero after adding VAL.** There is no pair of Davis hands represented in the same two illustration sections within either documented Currier variety. Even allowing one sheet per cell, the largest balanced sheet-disjoint crossing is zero. Removing any sheet cannot create a crossing. Learning a spelling preference in one section and testing it in a second is therefore unsupported before any spelling selection.

The original split supplies 47 TRAIN groups and another 27 VAL groups after the exclusion, representing 38 and 48 physical sheets cumulatively. We inspected only the published attributions, the physical collation and the IT/ZL metadata for the 169 eligible page panels. Both witnesses had to agree on the locus stratum. We included metadata for loci otherwise ineligible for a spelling test, so the numbers are an optimistic ceiling on usable writing. TRAIN supplies 87 usable panels in 41 groups on 34 sheets. TRAIN plus VAL supplies 138 panels in 67 groups on 43 sheets. Panels on a sheet may contribute to several cells; each sheet can be used only once in a crossing. Metadata and all near-crossings · [Physical collation](CONJUGATE_SHEET_SPLIT_FEASIBILITY.md)

| Currier | Davis hand | Section code | TRAIN sheets | TRAIN + VAL sheets |
|---|---:|---|---:|---:|
| A | 1 | H, herbal | 18 | 23 |
| A | 1 | P, pharmaceutical | 3 | 3 |
| A | 1 | T, text only | 1 | 1 |
| A | 3 | S, marginal stars | 1 | 1 |
| B | 2 | B, biological | 4 | 5 |
| B | 2 | H, herbal | 3 | 3 |
| B | 2 | T, text only | 1 | 1 |
| B | 3 | H, herbal | 1 | 1 |
| B | 3 | S, marginal stars | 4 | 6 |
| B | 5 | H, herbal | 0 | 1 |

Every other documented cell is empty under these admission rules. Within B, herbal supports three hands, including the additional hand 5 sheet. Each pair shares exactly one section. In A no two hands share a section. The exact packing bound considers every subset of the four cells and how many distinct sheets their union can supply. Here the empty cell settles the bound before competition for sheets does. No leave-one-sheet-out learning/test split exists.

**Relation to E007.** The original six TRAIN views each had 0/480 passing one-factor contrasts. For example, E007 had four versus one exclusive folio groups for hands 2/3 in B herbal; today those groups occupy three versus one sheets. E007 required five exclusive folio groups per arm represented in at least three original training folds. The limiting hand in the only common section still has one group, and the second common section has none. Re-enumerating all 480 one-axis contrasts on the metadata ceiling gave zero with five exclusive groups on both sides on TRAIN and zero on all development groups. The fold condition cannot rescue any contrast. Accepting labels from either witness as an optimistic sensitivity still gave the same maximum of one shared section. Of 169 panels, eight lack an admitted Davis hand and a further 23 lack a known matched stratum. The original gate cannot support the proposed two-section hand comparison. No VAL fold assignments were invented. E007 used its original locus policies and page hand metadata. Its biological/cosmological cell should not be carried through today's exclusion of the mixed foldout. [Original comparisons](../reports/E007_METADATA_SUPPORT_REPORT.md) · [E007 protocol](../experiments/E007_metadata_protocol_v1.md)

Davis's Table 1 and prose were applied by folio and side. The explicit hand-5 recto f57r is admitted; its qualified verso and all seven panels of the mixed foldout are unresolved. Missing leaves and other scoped exceptions are never inferred from their neighbours. Missing Currier values stay outside A and B. The collation supplies sheet identity alone. The complete eligible-page audit includes unresolved pages and source labels, without lexical fields. Neither an allographic feature used to assign a hand nor a word frequency entered the analysis. [Attribution audit and source locations](../tools/hand_stock_attribution.py) · Crossing calculation
