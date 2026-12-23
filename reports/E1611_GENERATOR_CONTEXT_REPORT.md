# E1611 — The copying program transfers some local spelling information

## Plain-language account

We asked whether two saved outputs of the published copying program
could teach a model how to place two signs inside a Voynich word.
The models received the manuscript's overall sign preferences for
each position. The saved outputs supplied only how those preferences
change with immediate neighbors. This made it harder to succeed simply
by matching overall sign counts.

Both saved outputs improved prediction on the native choices whose
contexts were well represented in the training data. Their overall
scores were close to the model trained directly on the manuscript.
The comparisons were less certain when neither possible word had
appeared in native fitting. The frozen rule established neither a
clear mismatch nor compatibility across all cohorts.

Only about a quarter of the original choices passed the common
context requirement. The next study will test whether that limited
coverage persists when the native text and both fixed outputs get
the same number of examples for each word length and position.

## Frozen results

`UNRESOLVED_FIXED_COPY_LOCAL_CONTEXT_TRANSFER`, `AUDIT_PASS`,
freeze `d67582a1c71a32e8642d5b1d7c44c2dc5a57c99d`. Equal physical
group log2 gains per supported choice, with fixed-data group ranges.

| Witness and cohort | Copy 19 minus Shape | Copy 55 minus Shape | Native minus Copy 19 | Native minus Copy 55 |
|---|---:|---:|---:|---:|
| ZL, all | .140 [.080, .212] | .145 [.080, .221] | .006 [−.002, .018] | .002 [−.001, .006] |
| IT, all | .207 [.156, .269] | .206 [.149, .273] | .016 [.008, .025] | .017 [.008, .029] |
| ZL, both words unfamiliar | .383 [.182, .600] | .388 [.184, .597] | .015 [−.012, .051] | .010 [−.012, .038] |
| IT, both words unfamiliar | .334 [.189, .495] | .323 [.165, .491] | .048 [.021, .079] | .059 [.021, .111] |

Support 418/1,838 ZL and 1,036/4,312 IT choices, with 40 and 110
unfamiliar choices respectively. Both gates pass. The fixed 19/55
artifacts retain 2,851/3,152 training words at the allowed length
and roles. The two outputs are fixed and their seeds and rules
are manuscript-informed. They provide no independent evidence
about historical copying. This comparison grants native marginal
information and conditions on shared context support. It does not
establish joint generative adequacy, a language, or a certified
intermediate breakthrough.

All exact posteriors, original records and exposure counts agree.
Maximum resampling difference 2.221e-16. Producer 3.208 s,
auditor 3.407 s, peak working set below 150 MB. Eight exact TRAIN
or fixed-synthetic passes closed. No new generation, code execution
from the source, native raw, protected, image or external access.
