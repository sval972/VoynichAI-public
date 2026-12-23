# Prospective E326: qualify family refusal before testing missing sources

Unregistered, unexecuted design. E325 recovery remains within a supplied family.
A high posterior over that family cannot show that the family contains reality.
Construct a separate exact finite-profile refusal statistic, not a translation
confidence score. Freeze all code, fixtures, predictions and independent checks
before running any statistical cases.

For ordered categorical observations and a fixed finite IID profile family H,
L_h is the full sequence likelihood. Q is the proper sequential Dirichlet(1/2)
mixture over all bin probabilities, including smoothing of unseen bins. Set
E_n=Q(y_1:n)/max_h L_h(y_1:n). Under each h, this is dominated by Q/L_h, a
nonnegative likelihood-ratio test martingale (supermartingale with support
restrictions). Thus crossing threshold 20 has false-rejection probability at
most 1/20 under any fixed member, even with repeated monitoring. E itself need
not be a martingale. This guarantee does not apply to arbitrarily dependent
manuscript words or a family selected using the same tested data.

This is an application of existing universal inference, not a novel theorem.
Ramdas et al. (2023), section 3.3.1, equation 16, presents a proper alternative
sequence density over the supremum null likelihood; sections 2.4–2.5 discuss
domination and threshold validity. Primary paper:
https://arxiv.org/pdf/2210.01948v2 (accessed 2026-10-08).
Wasserman et al., Universal Inference: https://arxiv.org/abs/1912.11436.
No likelihood fitted retrospectively to the full sequence is substituted for Q.

Qualification should exhaustively enumerate small positive and zero-support
families, prove normalization and conditional consistency of Q by exact sums,
check expected E<=1 under every null, check threshold-crossing probability bounds
over every prefix, and preserve unsupported observations as family refusal with
an explicit reason (never a silently infinite float). Contrast with a concentrated
but incorrect family posterior in fixed examples. Include priors/multiplicities,
ties, exact underflow and invalid inputs. A separate study will generate a
genuine source outside the E324 family, keeping channel misspecification and
source misspecification separately labelled. Thresholds must remain frozen;
failure to detect a close alternative is a negative result, not validation of
the family or permission to tune on the evaluation set.

## Plain-language explanation

**Question.** Can we detect that all the proposed answers are poor explanations?

**Approach.** Compare even the best proposed pattern with a general, properly
scored alternative that learns only from earlier observations.

**Findings.** None yet. This is a plan for checking the mathematics first.

**Limitations.** The proposed error guarantee assumes independent artificial
observations and a family fixed before testing; manuscript data require separate
work. Not rejecting a family does not show that it is true.

**Next step.** Freeze and qualify the refusal rule, then test deliberate missing
sources rather than interpreting candidate confidence as a decipherment.
