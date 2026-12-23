# Cycle 34 — Does q decoration prefer the preceding flank?

E1109 and E1111 found a preceding-y association after matching
the exact q-stripped base, page and line role. E1110 examined
an extra line state while preserving the preceding-y association.
The aggregate reverse prediction gain from E1231 and E1234 does
not identify a direction of a particular local rule. E1243
found that the tested longer word-interior predictors lose.

| Candidate | Distinguishing predictions | Decision |
| --- | --- | --- |
| Compare preceding-y-only with following-y-only at the same target base | A rule linked to the preceding junction favors preceding-y-only. A symmetric nearest-word y effect gives equal odds after fixing the count of y-ending flank words. A following-side rule favors the other direction. | Select. Both versions receive one y-ending neighbor, the same target base, page and line role. |
| Retune distal prediction | A less sparse longer model might improve on E1243. | Park. The registered comparison lost and no new restriction justifies a parameter rescue. |
| Infer direction from reverse likelihood | Reverse fits predict some complete lines better. | Park. This cannot distinguish production direction from distributional differences in the tested models. |

Use exact E1165 TRAIN frames with E1182 exclusions. Retain
noninitial, nonterminal target words, preserving their role as
second or interior. Test only discordant flanks. Remove at most
one leading q and exclude empty target bases. Previous and next
word endings stay fixed under permitted target decoration, so
the conditional reference is consistent. Within exact page,
base and role, condition on total q and flank orientations.
Compare symmetric odds with two fixed directional odds ratios.
Freeze support and inference before opening inputs.

This tests a particular conditional neighborhood rule, not
physical or historical reading direction. It does not distinguish
all line-level latent states, grammar or copying mechanisms.
Keep witnesses separate, and preserve all discarded roles and
nonvariable strata. No source scope opens with this decision.
