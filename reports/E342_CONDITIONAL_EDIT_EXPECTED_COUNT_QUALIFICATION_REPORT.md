_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E342: conditional edit fitting qualified on exact artificial references

All five mathematical gates PASS. A one-step regularized conditional EM calculation now matches an independent all-path reference. No corpus, language, copying or decipherment result follows. [Frozen protocol](../experiments/E342_conditional_edit_expected_counts_protocol.md); [independent validation](../results/E342/v1/validation.json).

## Question and calculation

The earlier edit predictor fitted a single minimum-edit alignment but scored every compatible edit path, including early stopping that leaves input unread. This qualification tests a different fitting operator consistent with that scored conditional law. The preceding surface string is fixed; no likelihood is assigned to it. COPY and equal-character SUBSTITUTE remain separate paths. DELETE consumes without emitting, INSERT emits without consuming, and STOP can terminate at any input position.

The producer computes forward and backward path masses, then posterior expected action and emission counts. The independent reference explicitly enumerates all compatible labelled paths. Across three fixed parameter profiles, seven previous words and fifteen target words, all315 conditional probabilities, expected-count arrays, input-consumption moments and stopping-position distributions agree exactly. The reference enumerates6,435 complete paths. All21 finite-word mass bounds and conservation identities hold: one STOP, exactly the observed number of emissions and at most the input length consumed.

Thirty-six simplex-direction derivatives match exact polynomial interpolation from168 independently enumerated probability evaluations. These are derivatives of the probability within normalized parameter rows, not unconstrained numerical finite differences.

Six fixed toy datasets preserve empty pairs, duplicates, repeated characters, unseen emissions and early stopping. One update per profile/dataset for EDIT_ONLY and a fixed quarter-edit whole-word mixture gives36 updates. Every update strictly increases its objective:18/18 in each mode. The mixture uses posterior component responsibility to weight path counts; the background and mixture weight stay fixed. It does not average mechanisms separately at each character.

The objective is **conditional MAP**, with Dirichlet shape one plus each pseudo-count: half per allowed action and one tenth per emission. It is not unregularized maximum likelihood or a posterior-mean estimate. Multiplying the log objective by ten gives an exact product: conditional word probabilities to power ten, action parameters to power five and emission parameters to power one. The before/after products and ratios are preserved without rounded-log certificates. No global optimum or multi-iteration convergence is claimed.

Twelve scientific fixtures and four independent tamper checks pass. They include generated empty output, early STOP, separate COPY/substitution counts, conservation, mixture endpoints, frequency-preserving duplicates, invalid inputs and typed resource refusal. The independent reference imports no production edit implementation. Shared fixture definitions are frozen, rather than independent data.


## Implications and next gate

Correctly fitting an operational model does not identify a physical writing process. Ordinary language can also yield edit-like dependence. E340’s negative fixed predictor is unchanged, and this is not a sweep over its parameters. Before any new native use, qualify a stable numerical implementation and bounded iterative resources, then freeze new mechanism and natural-language controls. Existing exposure restrictions and all original failures remain in force.

## Plain-language explanation

**Question.** Can we train the edit predictor using the same possibilities that it considers when making predictions?

**Approach.** On tiny invented strings, count every possible edit history and check a calculation that learns from their weighted average.

**Findings.** The calculation and independent reference agree. Every tested training step improves its specified training objective.

**Limitations.** This is a small mathematical qualification, not evidence that Voynich text was copied or edited, and not a reading. A better training score may still predict new text poorly.

**Next step.** Qualify a practical numerical implementation, then test new copying and non-copying controls before considering manuscript data.
