# E317: complete-output template bounds for exact word search

Independent exhaustive path, constraint, inequality and prefix-certificate audit PASS; all4registered gates PASS. The692global word modes/support/winningmasses equal E314 exactly.70048original terms/8312labelled writing paths/1640templates/415,604original-prefix inequalities checked. [Frozen protocol](../experiments/E317_template_bound_qualification_protocol.md); [independent validation](../results/E317/v1/validation.json). Artificial known-source controls only.

## Method and proof

Compile every labelled action chain that emits the complete observed output. Literal and spelling-rule actions fix sourcecharacters; background actions leave1..Bwildcards. Each template retains its actionstarts, labels and numeratorweight. For a candidate prefix, reject incompatible templates; constrain the source continuation to all remaining fixedslots and calculate its exact maximum including properEOS. At every actionstart, lower-bound the writing denominator using all rules guaranteed by fixedslots, including nonmatching-output rules. Unresolved rules are omitted only in this denominator LOWER bound. Divide by the product of those lowerbounds and sum all template terms. Every actual word/path term is bounded by its template term, hence the sum bounds any one word's complete pathmass.

Different templates may attain their source maxima at different words. Their sum is therefore ONLY a word-joint-mass upperbound, never an actual wordmass, evidence, posterior or bestpath. Intersect it with E314's independently valid first-action bound. A positive partialsum may stop compilation evaluation only after reaching that other bound, because the final minimum is already determined; a smaller unfinishedsum cannot prune. The independent reference sums EVERY template without this shortcut.

Actual candidate scores still sum all complete labelled writing paths with the original denominators/sourceprobabilities. Exact lexicalties, all sourcecharacters and strict bound<incumbent pruning remain unchanged. Compilecaps10000complete templates/100000partial states raise typed honest resource failures, with no verifiedmode/support/zero. Prior source engines/results remain unchanged.

## Qualification observations

Independent enumeration verifies every template's compatible originalwords, all writingpath counts/masses,117774guaranteed-rule subset checks and680exact constrained-source maxima against explicit tiny-source completion enumeration. Every one of415604original-prefix checks verifies jointmass<=combinedbound<=E314bound. All2,582saved searchbounds and complete/limited tree cover certificates are checked independently.

Twenty-four fixtures include12old scientific controls applied to the NEW class and12new template/proof cases: unique literal chains, overlapping multiunit emissions, chosen plus nonmatching-rule denominators, different words maximizing different templates, exact underflow, prefix incompatibility, compile/state caps, terminal prefixes and certificate tampering. Two deliberately expansion-limited searches preserve exact lower/upper frontiers and no verified answer. This finite qualification does not prove historical runtime improvement.

Registered gates:

- all692_global_modes_support_jointmass_exact_E314: **PASS**.
- all70048_template_path_prefix_constraint_and_tree_proofs_valid: **PASS**.
- all24_fixtures_two_searchlimits_and_template_limit_valid: **PASS**.
- operational_900seconds_1GiB: **PASS**.

Producer25.081s/peak130.02MiB; independent math20.063s/total59.350s. Closed actualPID guards27.400/62.453s/no storageevents;35,260previous hashes intact. CPUonly/no GPU/Azure/download/corpus/fitting/native/protected inputs/publication/contact/reset.

## Limits and next decision

E318 will repeat E315's fourhistorical queries with identical500expansion/time/memory/source/rule budgets, changing only this qualified bound. Preserve E313/E315longerquery failures. Even successful completion will supply the historical language, literal map and rule inventory; unknown Voynichsource/key/meaning remain unresolved. Next substantive investigation should explicitly challenge the supplied literal-map privilege before nativeapplication.

## Plain-language explanation

**Question.** Can the whole observed output help reject impossible word candidates safely?

**Approach.** List every allowed way to write the output, calculate a generous best-word bound for each, and check it against every small example and writingpath.

**Findings.** All692answers stay exactly the same. More than415000checks confirm the new bound is safe in these controls; it leaves fewer saved searchbranches.

**Limitations.** We supply the source language and writingrules. This proves the calculation on controls, not a Voynichreading or faster historical decoding.

**Next step.** Repeat the historical searches under unchanged budgets, then test unknown character mappings explicitly.
