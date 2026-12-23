# E052 v1 - Length-conditioned repetition under frozen Q

Frozen 2026-09-22 before new model-moment outputs. Reuse ten sealed E046 baseline count snapshots exactly, restored by E047 FrozenQ. No refitting, smoothing change, context search, new lexicon, terminal-tail modification or generator simulation. EVA_CODEPOINT occurrences only from E049; source witnesses separate. Existing E005 physical-group development folds select Q excluding each evaluated group. These adaptively reused folds are not main-holdout confirmation.

## Target and recurrence

For each source/fold and length L from1 to the maximum observed EVA length in that fold, compute z_L=Pr_Q(length=L), g_L=sum_{|w|=L} Q(w)C(w), and E[C|L]=g_L/z_L. Q includes the actual EOS probability at the final context, not merely survival to L. This is a supplied-length structural diagnostic, not a new unconditional prediction metric. Do not compare its value to bits per character.

For each length-t prefix state s=(last two characters), keep W_s=sum prefix probability, F_sc=sum prefix probability*count_c, and G_s=sum prefix probability*C. Prefix probabilities include character transitions but no earlier EOS. On emitting c with probability p(s,c) to s': W' +=pW; F'_d +=p(F_d+1[d=c]W); G' +=p(G+F_c). Start at ^^ with zero counts; initialize length1 from Q's EOS-excluded first row and length2 from ^a rows. Terminate each state's moments with that state's EOS probability. Save every length mass, unnormalized collision moment, conditional moment and surviving prefix mass. Finite summation is exact in model definition, evaluated with float64; no Monte Carlo uncertainty.

Check all transition rows against saved count formulas; first EOS=0, all required later EOS>0, nonnegative probabilities and row sums within1e-12. Require z_L>0, finite values, 0<=E[C|L]<=choose(L,2) within1e-10, and cumulative length mass plus survival-after-continuation=1 within1e-10. Independent moment comparison uses relative1e-11/absolute1e-10 tolerance. Stop on failure; do not silently change tolerances.

## Outputs and aggregation

Preserve per-source/fold probability tables, length moments, fit/evaluation physical-group lists, original-word C and corresponding conditional expectation, per-length denominators, per-folio and per-fold scores. Primary is equal-folio mean observed C minus Q E[C|L]. Secondary is pooled per-token difference. Include all folio signs, five fold residuals and leave-one-group-out range. Compare the saved E051 POOL/COLUMN means on the identical EVA cohort, without calling these differently conditioned references nested or independent. No acceptance tolerance, inferential p-value or language criterion is chosen.

This experiment intentionally does not produce a STA expectation: arbitrary EVA strings require canonical segmentation, which a simple character-count moment does not represent. Retain that limitation rather than reusing EVA lengths for STA. A first-moment match would not reproduce full multiplicity partitions or provide Hebrew evidence. A mismatch does not imply semantics; untested longer/local constraints may matter.

## Correctness, scope and resources

Before native computation, compare tiny-alphabet exhaustive word/EOS enumeration with the vector count/collision recurrence. Test uniform iid closed form, state-dependent EOS conditioning, one/two-character boundaries, repeated characters, asymmetric transitions, invalid probability rows and finite mass accounting. Independently verify native moments with separate per-character factorial moments H=sum weight*n_c(n_c-1), where emission updates H by2F_c. Use flat-state transition accumulation rather than the primary vector contraction. Recompute all source count probability rows and evaluated-word probabilities against E046 saved scores; check split/group separation and E051 observed totals.

Checkpoint after every completed source/fold. Local CPU, one BLAS thread, expected seconds to a few minutes,600-second cap and<40MB. No long unattended job, GPU/Azure, new data or main-holdout access. Save failures and report in plain language. If runtime approaches the cap, preserve completed folds and stop interpretation rather than extending silently.
