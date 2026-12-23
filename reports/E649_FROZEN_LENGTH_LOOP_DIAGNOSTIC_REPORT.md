_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E649: why the length-learning control loop stalled

## Plain-language explanation

**Question.** Our latest method did not recover a single one of 32 constructed
keys. Did it simply need more time to test the right guesses, or was it spending
its time on unhelpful guesses?

**Approach.** Read the saved search records and compare their guesses with the
answers used to construct the examples. Do not rerun or change the experiment.
Check that none of its rejected combinations contains the known correct answer.

**Findings.** The method tried 109 letter-length combinations across 29 examples;
three produced none. It never tried the known correct lengths, even when we
ignore letters absent from the example words. On examples with proposals, its
closest attempted guess still differs on 2–9 actually used letters. It correctly
rejected 73 regions, but these exclusions required 8–37 simultaneous length
assumptions. It also left 36 unfinished guesses and cleared none of that backlog.
Earlier searches' ten recovered keys remain valid.

**Significance.** Separating letter lengths from their actual encodings lost
useful connections for this particular search order and budget. About 44% of
recorded case time went into extracting and checking exclusions, on top of about
40% proposing lengths. The loop is correct on its checks but ineffective on this
cohort. The records do not show that a larger time budget would repair it.

**Limitations.** This is a retrospective explanation of artificial examples,
not independent evidence about how Voynich was written. We checked the planted
answer, which need not be the only possible key. Hamming distance is descriptive,
not a decoding probability; large cubes may overlap. The older pipelines have
different information and budgets. No manuscript language, sounds or translation
follow from this failure.

**Next step.** Close tuning of this length-first route. Test the value of a
different kind of information: one, two or four fixed word identities, with all
their possible spellings and internal cuts retained. First use known examples
and incorrect-word comparisons. No real plant/calendar label is established.
Independent medical source acquisition/quality review is another evidence route.

## Frozen arithmetic and resource accounting

The complete E648 output and independent ledger audit preceded E649 registration.
The diagnostic uses all 32 traces, exact E644 model/teacher records and original
blind/length-assisted answers. No full-factor load, compiler, solver, image,
native text, alternate key search or increase in the original caps. Teacher
values enter only this post-freeze analysis. Twelve scientific fixtures and
independent per-case/arithmetic audit pass; zero teacher-profile exclusions.

Case stops: 18 overall case caps, 14 scheduler/verification censors. Of the latter,
nine stop in length projection and five in private search. Exact-profile stages:
93 completed negatives, 14 unfinished and two not run. Generalization succeeds
79 times, censors 14 times and is absent 16 times. Cube verification accepts 73,
censors six and is absent 30 times. These are nested stage counts over 109
attempts, not independent observations or an additive case total. No final
scheduler proof verification runs. All raw nodes/states remain in per-case data.

|Recorded nonoverlapping phase|Seconds|Share of case time|
|---|---:|---:|
|proposal|687.40|39.91%|
|exact_profile|216.56|12.57%|
|generalization|450.80|26.17%|
|cube_verification|305.10|17.71%|
|final_proof_verification|0.00|0.00%|
|residual_filter_bookkeeping|62.70|3.64%|

The private proposal engine's 344.47s is
**inside** proposal time and is not added again. Total recorded case time is
timers are not silently allocated to solver phases. Original 60s limits were
soft checks between operations, as disclosed in E648. These timings identify
recorded costs, not a controlled causal algorithm comparison.

The 73 accepted cube sizes and every first/best distance are retained in the
source-bound summaries. No binary-volume coverage, p-value, minimum core,
unique-key claim or language score. A null best distance below means no proposal.
All 32 original length-assisted controls remain possible.

|Case|Old blind status|Planted doubled units|Best observed length distance|Verified cubes|Unfinished profiles|
|---|---|---:|---:|---:|---:|
|L0000|UNKNOWN_CENSORED|1|None|0|0|
|L0001|UNKNOWN_CENSORED|1|7|7|0|
|L0002|UNKNOWN_CENSORED|1|5|0|2|
|L0003|POSSIBLE|1|8|3|1|
|L0004|UNKNOWN_CENSORED|1|6|0|2|
|L0005|UNKNOWN_CENSORED|1|7|5|0|
|L0006|UNKNOWN_CENSORED|1|5|0|3|
|L0007|POSSIBLE|1|8|3|0|
|L0008|UNKNOWN_CENSORED|2|6|0|3|
|L0009|UNKNOWN_CENSORED|2|6|5|1|
|L0010|UNKNOWN_CENSORED|2|None|0|0|
|L0011|POSSIBLE|2|8|2|0|
|L0012|UNKNOWN_CENSORED|2|6|0|3|
|L0013|UNKNOWN_CENSORED|2|7|2|0|
|L0014|UNKNOWN_CENSORED|2|5|0|3|
|L0015|POSSIBLE|2|8|2|1|
|L0016|UNKNOWN_CENSORED|4|6|0|3|
|L0017|UNKNOWN_CENSORED|4|7|4|1|
|L0018|UNKNOWN_CENSORED|4|7|1|2|
|L0019|POSSIBLE|4|2|4|0|
|L0020|UNKNOWN_CENSORED|4|5|0|3|
|L0021|UNKNOWN_CENSORED|4|6|7|0|
|L0022|UNKNOWN_CENSORED|4|None|0|0|
|L0023|POSSIBLE|4|2|4|1|
|L0024|UNKNOWN_CENSORED|8|7|0|2|
|L0025|POSSIBLE|8|7|6|0|
|L0026|UNKNOWN_CENSORED|8|9|1|2|
|L0027|POSSIBLE|8|7|2|0|
|L0028|UNKNOWN_CENSORED|8|7|2|0|
|L0029|POSSIBLE|8|8|7|1|
|L0030|UNKNOWN_CENSORED|8|6|2|1|
|L0031|POSSIBLE|8|7|4|1|

Both E649 guards terminate cleanly without physical storage events. Existing
protected splits, source bytes, dictionary/tokenization and all prior failures
are preserved. No GPU/Azure/publication/contact/reset. E648 native readiness
remains FAIL; this diagnosis grants no native search permission.

[Protocol](../experiments/E649_FROZEN_LENGTH_LOOP_DIAGNOSTIC_PROTOCOL.md),
[summary](../results/E649/v1/summary.json),
independent audit.
