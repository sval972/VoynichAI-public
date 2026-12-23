# E1615 — Two local forecasts beat two broader pair models

## In plain language

We covered two separated signs inside each word and asked three models
to guess both signs. One used the immediate neighbors of each gap.
The other two borrowed examples from words of the same length, line
position and outer signs. Those two models agreed about the chances
of each sign on its own. They differed in whether they learned which
signs occur together. Every model could choose any of 676 ordered pairs.

The local model assigned higher probability to the recorded answers in
both readings, including patterns the models had never seen in training.
The two broader models both lost ground. Learning the pairs directly
also performed worse than learning their separate frequencies overall.
The audit reproduced the result. It favors the specific local forecast
over these two ways of borrowing evidence from other words. Distant signs
could still relate through a different structure or context. The next
question is whether order preferences survive when two spellings have
exactly the same adjacent sign pairs.

## Frozen result

`LOCAL_TWO_HIDDEN_SIGNS_FAVORED`, `AUDIT_PASS`, freeze
`ee7261fc071259d2be30f69a7d69c797754f48e2`. Each row gives equal-group
mean and the descriptive 95% group range in bits per hidden pair.

| View and cohort | LOCAL − LATENT | LOCAL − COUPLED | COUPLED − LATENT |
| --- | ---: | ---: | ---: |
| ZL all | +.344161 [.272656,.416152] | +.358463 [.284549,.432268] | −.014301 [−.025940,−.004269] |
| IT all | +.541865 [.454803,.642377] | +.570212 [.484127,.675951] | −.028347 [−.046950,−.010164] |
| ZL unseen mask | +.187344 [.097521,.274209] | +.207160 [.114857,.293678] | −.019816 [−.043005,−.002398] |
| IT unseen mask | +.338515 [.232482,.452722] | +.356709 [.247385,.471303] | −.018194 [−.045785,.006641] |

All eight LOCAL comparisons clear the frozen mean and lower bound.
The exact matched-marginal contrast has no advantage for COUPLED.
Both mixture models put substantial weight on a broad, explicitly
coarser context. The experiment compares these fixed mixtures and
allows other dependence models. Target length, roles and two fixed
positions were supplied. No physical alphabet, meaning, language or
certified intermediate breakthrough is established.

ZL contributes 2,041 words in 42 groups and 842 unseen masks in 42.
IT contributes 4,811 words in 45 groups and 1,636 unseen masks in 45.
Movable support is 843/39 and 2,910/45 overall and 199/35 and 666/43
unseen, respectively. All scored words are included. Pair recipes,
exact observed probabilities and all fixed group draws are preserved.
Maximum audit difference 3.331e-16. Producer 13.15 s and auditor
13.01 s, both below 145 MB. Two TRAIN passes consumed and closed.
No E1614 outputs, raw, protected, image or outside sources.
