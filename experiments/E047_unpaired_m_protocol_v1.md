# E047 v1 — Partner-free m-ending specificity control

Frozen 2026-09-22 before any new normalizer, fit or score. Reuse exact E046 ten Q snapshots, ALL_EVA frame and scores, unchanged physical folds/split. No character refitting, main-holdout computation, new corpus, image or language search. This is an adaptive development comparison.

## Category and normalized density

C_M={nonempty original strings w: len(w)>=2 and w ends in m}. C_O is every other nonempty string, including the one-character m. These categories do not name a counterpart or canonical unit. Role first retains Q exactly. For interior/last words fit category counts over ALL nonfirst fitting words. GLOBAL p_M=(N_M+0.5)/(N_M+N_O+1); LINE p_M(role)=(N_role,M+20*p_M,GLOBAL)/(N_role,M+N_role,O+20). Keep zero-count rows; GLOBAL has1 nominal probability row, LINE3 including global backoff. This matches E046 choice smoothing/nominal capacity but changes grouping and coverage, which must be disclosed.

For each frozen Q compute z=Q(C_M). Then M_GLOBAL/M_LINE assign Q(w)*p_M/z to C_M and Q(w)*(1-p_M)/(1-z) to C_O, conditional on role. Two category sums equal p_M and1-p_M, so the density remains normalized. Every nonfirst word can change; first words remain fixed. No pseudo-partner, suffix search, canonical-panel replacement or length truncation.

## Absorbing-state normalizer

Q's alphabet is the same25 fixed EVA symbols. Internal states are all625 ordered two-character contexts ab. Set T[ab,bc]=P_Q(c|ab), adding transitions by c, and d[ab]=P_Q(EOS|ab)*1(b=m). Solve (I-T)h=d in float64. Each transition row has positive EOS probability, ensuring invertibility/absorption. Initial emission has EOS excluded as in E046. Compute z=sum_a P_Q(a|START,START)*sum_b P_Q(b|START,a)*h[ab]. EOS after the first character is deliberately omitted, excluding the one-character m. Do not infer z from observed word frequencies.

Save full state table (char probabilities, EOS, h), initial and one-character rows, z, residual infinity norm, minimum internal EOS, and residual/minimum-EOS error bound. Require0<z<1, h in[0,1] within1e-12, max row-sum error<=1e-12, residual<=1e-12 and conservative solution error bound<=1e-10. No clipping/renormalization to rescue an invalid solve.

Independently verify each z by forward probability propagation, beginning with the joint probability of the first two characters. At each step accumulate mass absorbed with last character m, then propagate all character transitions; the current surviving mass bounds all missing target probability. Stop when survival<=1e-13, hard limit10,000 steps. Require solve z inside [accumulated_m,accumulated_m+survival] up to1e-12 floating tolerance. This error bound is numerical, not a statistical confidence interval. Full absorption plus one-character mass and survival must remain1 within1e-11. Use separate recurrence implementation, not the dense inverse, for verification.

## Outcomes and predictions

Compare Q, all six saved E046 GLOBAL/LINE models, and new M_GLOBAL/M_LINE on identical original ALL_EVA words, separately ZL and IT, five unchanged folds. Preserve original word/EOS losses, category, fitting counts, Q normalizer, role choices and all per-token new probabilities. No raw old length-conditioned scores enter comparisons.

Report equal-folio mean bits/original character (primary), weighted bits/character, bits/token, every folio/fold, negatives and first/M/O saved-bit contributions. Fixed contrasts: Q->M_GLOBAL, Q->M_LINE, M_GLOBAL->M_LINE; each of six existing family densities -> M_LINE; and each existing GLOBAL -> M_GLOBAL. Positive means the destination reduces loss. Do not combine witness results as independent replications.

P1/general-layout prediction: M_LINE beats Q and M_GLOBAL in positive mean-folio gain in both sources, with M_GLOBAL->M_LINE positive in>=4/5 folds each. Pair-specific benefit criterion per family: its LINE density beats M_LINE in both source mean-folio scores and>=4/5 folds each. Report all three. Generic-dominance criterion: M_LINE beats every pair LINE in both means and>=4/5 folds each. No prior winner prediction between pair and unpaired models; failure of either criterion is informative and cannot be relabeled equivalence. No p-values, inferential ranking or claimed historical identity. Similar nominal capacity is not identical model behavior or coverage.

## Verification and limits

Tests before native run: analytic memoryless toy Q with known m-category mass including one-character exclusion; initial EOS normalization; first-word identity; finite category mass preservation; complement weighting; positive unseen category smoothing; sparse/zero-count role backoff; invalid matrix/word rejection; solve residual; independent forward interval. Recheck every E046 baseline probability on evaluation words. Independent verifier reconstructs category fitting counts, forward normalizer bounds and every new score/aggregate from original E046 frame and pinned counts. Prior seals unchanged.

Local CPU target under2minutes, hard cap5minutes checked after each of10 source/fold checkpoints; <=40MB new output. NumPy2.3.2 already installed; no new dependency/GPU/Azure. Notify before native execution. Save partial folds and fail rather than silently extend caps. Every report includes plain-language explanation, numerical bounds, negative results and the unequal affected-word scope. Further experiments only after verification/seal/local commit and allowance check.
