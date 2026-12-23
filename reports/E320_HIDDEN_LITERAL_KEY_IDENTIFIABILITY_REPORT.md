# E320: blind literal-key recovery and exact source-label ambiguity

Independent raw-forward audit PASS; all4registered gates PASS.64training observations recover the correct observable source/key equivalenceclass in12/12artificial worlds. **Zero unique labelledkeys** are identifiable:each hypothesis retains an exactlyequivalent relabelled-source/inversekey alias. [Frozen protocol](../experiments/E320_hidden_literal_key_identifiability_protocol.md); validation.

## Design and observations

Two frozen two-letter properEOS sourceprofilesS0/S1, eachcoherently relabelled a<->b, crossedwith two literalkeys to outputglyphs x/y give8candidate hypotheses/fourobservable equivalenceclasses. Everycandidate shares B2/unitsx,y/epsilon1/5/no spellingrules/order2alpha1/10. The literal glyphs collide with background emissions. No dictionary or originalwordlength supplied.

Explicitfinite observation design conditions EVERYmodel/generator on the same15outputstrings of length0..3, using eachcandidate's own sum of complete open-source marginals as normalizer. This is a truncated-output controlledstudy, not an unconditioned corpusdensity result. Allwordlengths up to2*observedlength and fullpathsum/properEOS remain included. Independent rawforward references verify all120bins and8conditionalnormalizers exactly.

12worlds use2profiles*2keys*3registeredseeds, each128exact categoricaldraws. Generator writes separate blindoutputs and answerfile; decoder reads only first64training outputs, scores nestedprefixes1/8/64, and freezes every exactlikelihood/posterior/tie before independentgrader sees answers. Last64outputs/world remain reserved; no predictive/wordaccuracy claims from those heldoutoutputs. Decoder source/map family and writingparameters are supplied.

| Training observations | Correct observable class | Unique labelled key |
|---:|---:|---:|
| 1 | 8/12 | 0/12 |
| 8 | 8/12 | 0/12 |
| 64 | 12/12 | 0/12 |

No multiple-observable-class likelihoodties occurred in these36decisions; every decision retains at least the two coherent source/key aliases. A uniformprior across8hypotheses produces paired exactposterior equality and maximum single-labelled posterior<=1/2 regardlessof observed sample. The underlying relabel symmetry follows from mapping sourcecounts/contexts/letterspellings and literalmap coherently: eachsourceword/path has an equallyweighted renamed counterpart emitting the sameglyphs. This equivalence is not resolved by more text within this model; external constraints or a specifiedsource semanticlabel convention are needed.

Registered gates:

- all120_open_bins_8_conditional_profiles_exact: **PASS**.
- all36_blind_decisions_aliases_posterior_caps_valid: **PASS**.
- at_least10of12_n64_observable_classes_recovered: **PASS**.
- operational_300seconds_peak512MiB: **PASS**.

Producer0.903s/peak25.90MiB; independent math2.766s/total42.793s;35,362previous hashes intact. Generator/decoder/auditor actualPID guards4.918/3.011/46.025s closed/no physicalstoragefault. CPUonly/no GPU/Azure/native/protectedtext/sourcelearning/download/publication/contact/reset.

## Inference, limitations and next research

This is a positive blindrecovery control under a tiny suppliedcandidatefamily, with an explicit negative semantic-key identification control. It is not generalunknown-language recovery, a Voynichletter assignment, or evidence that a real linguistic pair is indistinguishable. Candidates are artificialcountprofiles; no languagesnamed. High observable-class likelihood still leaves aliassourceletters and erasure-induced wordambiguity unresolved. Earlier E259/E194unknown-source failures and E223/E226closedfamily controls remain distinct/preserved.

Next registered E321 should open the reserved artificialheldoutoutputs only after its decoding/predictive protocol is frozen: compute full Bayesian wordmixtures over all8aliases, preserve exact pairedword ties, compare observable wordpairs with oracleoriginalwords generated from the same explicitconditional design, and audit predicted likelihoods independently. Report arbitrary sourceletterlabels separately from observable wordpairs. No nativeapplication yet.

## Plain-language explanation

**Question.** Can the program find a hiddenletter key, and can some different keys look exactly the same from the text alone?

**Approach.** Hide keys in small artificialdatasets, test allcandidates without seeing answers, and keep alternative sourceletter descriptions that produce identical text.

**Findings.** With64observations it finds the correct observable pattern in all12tests. Two renamed source/key descriptions remain tied in every case, so the actual letterlabels are not uniquelydetermined.

**Limitations.** This supplies a tinyfamily of sourcepatterns and knownwriting rules. It does not discover Voynichlanguage or prove a translation. Backgroundwriting can also hide individual words evenwhen the overall pattern is known.

**Next step.** Decode reserved artificialtext while keeping those ambiguities visible, then use its limitations to guide broader controls.
