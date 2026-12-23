# Corresponding admission and grade lines fit when training lines may differ

The construction uses the 97 IT and 29 ZL hand 1/A/herbal ordinary lines already screened and measured in literal EVA. There are 28 corresponding addresses. Requiring shared admission and grade while allowing different training lines gives **one verified 480/144/144 allocation**. The 778 eligible ZL units bound the number of disjoint complete allocations above by one. Requiring shared fitting lines as well still gives zero. [Earlier exact-width result](ACTUAL_LINE_WIDTH_DECISION.md)

| Role | IT lines | ZL lines | Physical sheets used |
|---|---:|---:|---|
| Fitting | 17 | 18 | Five IT and six ZL, one sheet common to both |
| Admission | 6 | 6 | One |
| Grade | 5 | 5 | Three |

The admission lengths are 35/28/27/21/20/13 in both readings. The ordered grade lengths are 25/28/46/22/23 in IT and 25/28/45/22/24 in ZL. The grade spans q2-2, q4-1 and q6-2. These are three sheet clusters for one shared prediction. Same ordinary-line address neither establishes identical ink coverage at the final clip nor confirms one-to-one internal sign correspondence.

The selector enumerated shared sheet subsets by size and lexical sheet ID, and found a common ordered line plan using both width components. It selected the first disjoint admission–grade pair leaving an exact fitting plan for each reading. The verifier checked all lengths, within-role order, final clips, minimum three units, distinct loci and the union of groups and sheets across both witnesses. A second calculation exhaustively checked 128 tiny paired layouts, including witness-only lines. No new corpus query was needed. Frozen construction · [Selector and checks](../tools/shared_grade_layout.py)

**What the two readings could establish.** A four-sign invented reader learned one permutation per reading and per offered profile from fitting lines. It chose on the admission lines. Both readers had to select the same correct profile and each had to beat the other reference, a direct fitting-line trigram model and fitting-line unigram on later signs. The two views shared one underlying line at each common address, with separate omitted positions and a 2% chance of substitution on the second view. Forecasts respected every line edge. All 16 trials per offered source selected the right profile in both views. Fourteen of 16 A trials and six of 16 B trials also cleared all three grade comparisons in both readings. Both views refused all 16 unoffered trials.

Both positive sources were explicitly second-order Markov writers. Copying their stored lines reproduces their outputs and scores exactly under the same observation process. Thus these two rivals can meet the proposed conjunction. A joint forecast could measure predictive transfer across the two transcriptions, but these controls give no means of identifying a language or excluding mechanical copying. This exercise used invented signs only. All cases and separate gains · [Invented control](../tools/shared_grade_invented.py)
