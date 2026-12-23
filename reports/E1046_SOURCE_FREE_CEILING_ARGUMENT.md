# E1046 — Conditional exact-fit ceilings, not predictive accuracy

**Question.** What can a deterministic answer based only on a fixed key recover
when identical keys occur with different supplied answers?

**Approach.** Partition the supported finite records by that key. Keep unsupported
inputs under the existing forced-abstention policy. Do not fit a new classifier.

**Finding — analytic argument.** For one key, a deterministic function returns
one label or abstains. It can be correct on at most the largest label count in
that group. Choosing any maximum-count label attains that count, using all answers
as an oracle. Summing over disjoint groups gives the exact oracle fit ceiling.
Unsupported cases contribute zero only because the declared policy forces
abstention; this is a policy loss, separate from conflicting supported answers.

Splitting a group by writer label cannot reduce the sum of maxima: the count of
any fixed label across the subgroups is at most their separately summed maxima.
Thus the plane-plus-writer ceiling is at least the plane-only ceiling. A fixed
writer-conditioned predictor is bounded by the former, provided its predictions
are constant for each plane-plus-writer key. It can exceed the plane-only ceiling.
E1045 uses writer labels for exclusion, so ignoring that input would give an
invalid bound. Saved prediction constancy and memberships are checked explicitly.

**Limitations.** The maxima use every provided answer; they are not achieved
unseen-data accuracy, learnability, a decoder, a physical or semantic annotation,
or a cipher key. A conflict refutes perfect recovery only for that precise key
family and finite supplied-label cohort. It does not reject other features,
statistical priors, native readings or manuscript decipherability. Provider labels,
model grid cells and writer numbers remain unverified physical truth.

**Next step.** Qualify dictionary versus sorted-run partitions, all memberships,
maxima and writer-dependent counterexamples; freeze before the saved-data audit.
Finite enumeration checks the implementation and corroborates this argument;
it does not substitute for the general conditional proof. Preserve the original
classifier's failure and keep test/native bodies closed.
