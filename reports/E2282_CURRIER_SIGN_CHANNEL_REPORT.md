# A fixed probabilistic sign conversion still falls short for Currier B in FSG

## Plain-language account

A one-to-one alphabet key was too restrictive in an earlier comparison of the two Currier spelling styles. This time each input sign could produce several alternatives with any probabilities, and different signs could share an output. All words on a leaf had to use the same conversion. We gave the model word length, sign position and terminal-word role. To assess its best possible score, we let it choose a separate conversion for every leaf after seeing that leaf's answers.

In the FSG transcription, even that favorable conversion of A into B fell short of simply predicting from other B leaves. The gap was at least **.01655 quadratic-score units per sign**, with a 95% fixed-score group interval of .00625 to .02621. An independently calculated upper bound on the best possible conversion accounted for unfinished numerical optimization. This rules out a broader explanation of this forecast gap than the earlier single-key result.

Neither EVA transcription cleared the same criterion. In the reverse direction, the flexible after-the-fact conversion erased the single-key deficit in IT and FSG, both pooled and within illustration section. A conversion learned entirely from other leaves did not achieve that rescue. Distinct sections, vocabularies, scribal practices, and editorial readings can still affect these differences.

| Pooled reading and target | Loss with best one-to-one key | Loss with stochastic conversion learned elsewhere | Lower bound on loss for every stochastic conversion |
|---|---:|---:|---:|
| ZL A | .01052 | .01336 | −.07762 |
| ZL B | .04560 | .02485 | .00068 |
| IT A | .04034 | .02176 | −.03610 |
| IT B | .04311 | .02416 | .00703 |
| FSG A | .04413 | .01449 | −.02252 |
| FSG B | .05284 | .03244 | .01655 |

Positive values favor the same-style reference. These are quadratic probability scores and have different units from the earlier log scores. The largest optimization uncertainty for any FSG pooled B group was .000088. The grouped intervals do not include training-distribution or study-selection uncertainty. Requiring the same illustration section left five B groups in each reading, below eight. Agreement across all three readings, a historical mechanism and independent breakthrough status remain unestablished.

## What to test next

A position-independent conversion cannot make a sign reveal more about its position than the original sign did. Hide the sign's position and ask whether the target-style reader can recover it more often than even the best source-style reader, using the same word geometry. This can isolate an understandable reason for the shortfall. Compare full coverage with identical physical line locations across readings, preserving their separate spellings.

All eight derived TRAIN admissions closed. The auditor checked the gradient using direct prediction residuals and the maximizing extreme-point matrix and reproduced every group. The controls separated a learnable stochastic split from a position conflict. Freeze 5c6fa3a750ef18e9e690c54fc31d89934a0fa298. Summary SHA256 fe1ec2afb277cc44b88d7f233989938c306614ecba7dbf5637729334caa88229. [Protocol](../experiments/E2282_CURRIER_SIGN_CHANNEL.md)
