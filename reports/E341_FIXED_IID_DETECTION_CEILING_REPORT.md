# E341: detection ceiling for a fixed close alternative

Independent arithmetic audit PASS; 4/5 registered gates PASS; joint quantitative diagnostic **FAIL**. The registered prediction that the 512-observation ceiling would be below one half is **FAIL**. The exact outward ceiling is 51604220389/100000000000, about 51.604220%. Preserve this failed prediction; do not change the sample count, alternative or inequality after seeing it. [Protocol](../experiments/E341_fixed_IID_detection_ceiling_protocol.md); [validation](../results/E341/v1/validation.json).

## Question and fixed laws

How much rejection power can any single valid size-1/20 test have against the declared E334 close-channel alternative at the existing sample budget? Match each of the 24 source-S0 key permutations to its same-key E324 null. Keep the source counts, literal mapping and all 21 finite-window outcome bins. Null epsilon is 1/5; true epsilon is 9/40. Epsilon is an action weight, not a character-error probability. These are proper laws conditioned on the previously fixed output window, not manuscript word distributions. All rows have positive support. No new draws, refusal decisions, numerator fitting or native features enter the calculation.

## Exact certificate and result

For null p and true q, let delta = sum((q-p)^2/p). The ordered n-observation IID product has chi-square divergence delta_n = (1+delta)^n-1. Cauchy-Schwarz gives total variation at most sqrt(delta_n)/2. Consequently every refusal event A satisfying P_p(A)<=1/20 obeys P_q(A)<=min(1,1/20+min(1,sqrt(delta_n)/2)). Any-prefix refusal by n is also an event in the complete n-observation sample. This is a standard probability inequality, not a new theorem.

Square-root lower/upper endpoints are exact fractions on a denominator-10^12 grid. Integer-square certificates verify both endpoints and width at most 10^-12. The upper endpoint gives an outward power bound. Exact probability products, aligned rows and all 120 records are retained in profile certificates; percentages below are rounded descriptive displays of those exact bounds.

| Observations | Exact outward power ceiling | Percentage display |
|---|---|---:|
| 1 | 8434827653/125000000000 | 6.747862% |
| 8 | 199085747197/2000000000000 | 9.954287% |
| 64 | 385125472003/2000000000000 | 19.256274% |
| 192 | 614056692541/2000000000000 | 30.702835% |
| 512 | 51604220389/100000000000 | 51.604220% |

Every key permutation has the same bound at each checkpoint. The ceiling constrains what a size-valid test can achieve in this fixed ideal IID problem; it is not the measured power of GENERAL, STRUCTURED or HYBRID. It allows power as high as approximately 51.6% at 512, so it does **not** establish the stronger registered below-half statement. It also does not explain every aspect of E334's observed zero refusals among 48 close cases. It establishes that near-certain detection at this budget is unavailable under the stated size constraint and this bound. No post-outcome sharper-bound or sample-size grid follows.

## Independent qualification and limits

Producer and independent auditor agree on 247 ordered toy-sequence nodes, 17 mass/divergence moments, 2,156 event comparisons, all 120 profile certificates and eight scientific fixtures. The auditor uses a separate recursive sequence tree, second-moment divergence formula and binary-search integer root; it imports no producer ceiling implementation. All admissible toy refusal subsets obey their ceilings. Producer 4.324s; independent math 2.341s, total 47.831s; 37,373 prior bindings remain intact. Both closed guards recorded no physical storage fault.

This result assumes independent draws from these fixed finite distributions and a single test with the specified null false-refusal bound. It does not cover dependent native words, a collection of simultaneous tests, unknown normalization, semantic accuracy or eventual decipherability. Registered PRNG streams are descriptive benchmarks, not a theorem about a probability distribution over arbitrary seed choices. E327's original power FAIL and E334's 48 confident, unrefused close cases remain unchanged. No calibration of native translation confidence follows. CPU only; no new corpus/image access, GPU, Azure, external publication, contact or reset.

## Plain-language explanation

**Question.** Can a trustworthy test reliably notice the small change in our artificial writing process with only 512 observations?

**Approach.** Compare the exact chances of every possible short output under the original and slightly changed processes. Use a general probability bound to limit what any test could detect while keeping false alarms low.

**Findings.** At this budget the bound allows detection in at most about 51.6% of cases. Our prediction that it would be less than 50% failed. Strong relative confidence still cannot guarantee that the assumed process is correct.

**Limitations.** This is an upper bound for a small artificial system, not an actual detection rate or a statement about the manuscript. It does not prove that our current test is as good as possible.

**Next step.** Consolidate these qualifications and failures in the internal paper, then test the separately registered question of whether the previous whole manuscript word helps predict the next word beyond its length and ending.
