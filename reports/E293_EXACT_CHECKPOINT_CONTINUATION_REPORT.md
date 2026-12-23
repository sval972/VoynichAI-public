_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E293: exact continuation from a saved fitting checkpoint

All three checkpoint qualification gates and the independent arithmetic audit PASS. Original qualified fitting, uninterrupted continuation and segmented7→23→60 saved/reloaded updates have exactly identical complete results on four source-free controls. No writing model, M-step, penalty, source prior or scientific outcome changes. [Protocol](../experiments/E293_sparse_fit_resume_qualification_protocol.md); [validation](../results/E293/v1/validation.json).

## What is qualified

Use the four E285 sparse-rule/background cases and its supplied six-word prior. Complete labelled-path generation supplies exact expected raw counts totaling1,000 per case; these are expectations, not1,000 independent observed tokens. The channel includes literal/rule/background collisions and one zero-rule case. Each execution uses zero initialization, ridgeone, the qualified fixed-base Newton update and60 EM updates.


Ten scientific tests cover original-fit equality, JSON roundtrip, several cuts, completed-prefix replay, unchanged prefix objects, invalid budgets/nonconsecutive traces/input mismatch, and a simulated callback stop after a completed iteration. On the four full controls, all theta,61 trace rows, final likelihood/posterior/context/rule/background records and result fields agree exactly. Twelve saved cut files match uninterrupted prefixes and hashes.

The independent labelled-path reference checks244 training likelihood values,240 expected-count M-step gradients and172 final original probabilities/posteriors, including all final observation moments. It imports no producer expectation or optimizer kernel. Penalized progress is nondecreasing within the declared tolerance; the zero-rule control remains fixed. 34,109 prior unique hashes remain intact. Exact replay does not establish global optimization, unknown spellings, a native key or correct historical readings.

## Operations and next run


This is application-level checkpoint continuation, not proof of recovery from torn filesystem writes. Actual storage events still require stopping and notifying the human. Future historical checkpoints use distinct complete-update snapshots and bind all immutable inputs before resume; quotas or registered time caps stop between completed updates/folds, with incomplete research gates unscored.

Next separately register the20 fitted conditions from OLD100/EXPANDED1000 × TOP1/TOP3 × five folds, with uniform controls, all60 updates, all false proposed rules and matched source prior/background. E292's planning estimate is roughly30–60minutes producer and30–60minutes audit, with90-minute phase caps and checkpoints everyfive completed updates/fold. Only after all fits are frozen may the existing427 queries/500 development cases be scored. Preserve closed-word omissions/infinite losses, RAW comparison, ties/high-posterior wrong guesses and the earlier proposal-precision failure. No parameter/restart/threshold grid or native adoption follows.

## Plain-language explanation

**Question.** Can a longer training run be paused and resumed without changing its result?

**Approach.** I compared uninterrupted fitting with runs saved and restarted at several points, using fully checkable small examples.

**Findings.** The resumed runs produce exactly the same values and uncertainty calculations. A separate method verifies the fitting arithmetic.

**Limitations.** This does not prove that a damaged or partly written file is recoverable. It also says nothing about whether the learned meanings are true.

**Next step.** Run the registered historical recovery comparison with these checkpoints, so completed work survives a normal interruption.
