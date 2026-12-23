_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Planning after the bounded recovery comparison: unknown mappings and open source support

Planning only, written while E294 fits are running. No new experiment is registered or executed by this brief. No native language, literal value, cipher family or reading is adopted. E294's recovery result is not yet known. Its20 complete models must finish/checkpoint and receive the frozen independent audit before selecting the next measured intervention.

## Keep the decipherment bottlenecks explicit


Do not run another broad rate/restart/threshold grid. Use E294 to decide whether the inferred spelling inventories help actual word recovery, improve conditional density, or create false certainty. Preserve closed dictionary omissions83/full canonical infinite loss and all known-negative controls. Unknown-literal/source discrimination needs a separately frozen challenge in which supplied mappings/source identity are explicitly hidden, with failure/refusal controls before manuscript adoption.

## Candidate open-vocabulary composition: reverse spelling automaton

This is an unqualified mathematical architecture proposal, not an established result or novelty claim. The aim is exact observation evidence under a proper stopped forward n-gram source and the same spelling-availability writing channel, without enumerating exponentially many possible originals. E284's earlier design brief handles a length-only channel; spelling-dependent denominators require additional state.

Every writing action consumes1..B original code points and emits at least one observed code point. Therefore an observation of lengthm permits only original lengths0..B*m, a bound derived from the observation rather than a supplied true original length. Python code-point/string units remain an explicit transcription assumption, not a physical glyph claim. No deletion or zero-width emission can be added silently.

Consider building the original suffix from right to left and decoding observed emissions from right to left. At a new original position, remaining forward-source length is the entire suffix lengthr already built. Available spelling rules depend only on that suffix; adding letters farther left cannot alter the previously processed action denominators. A deterministic pattern automaton over **reversed proposed spellings** may encode all rules that start at the current leftmost position. Its outputs identify complete matching rules; its state must preserve the information needed when additional letters are prepended. Qualify this automaton independently, including overlapping/composite spellings and failure-link outputs.

For a forward order-two source, reverse construction need not invent a different normalized reverse language model. Keep the original forward conditional factors and resolve them as enough characters become available. Let the existing suffix begin h1,h2. Prepending c when the old suffix length is at least two resolves the factor P(h2 | c,h1). When the old suffix length is one, prepending c resolves the original end factor P(EOS | c,h1). The first reverse character contributes no resolved factor yet. At final acceptance:

- Lengthzero contributes P(EOS | BOS,BOS).
- Lengthone c contributes P(c | BOS,BOS) P(EOS | BOS,c).
- Lengthatleasttwo with prefix c1,c2 contributes P(c1 | BOS,BOS) P(c2 | BOS,c1); the end and all interior factors have already been resolved.

Multiplying these potentials should reconstruct the **same** forward source word probability. Reverse one-character potentials are not themselves normalized generation probabilities; only the complete boundary product has the declared proper source interpretation. Empty/one/two-character boundaries and original EOS placement are primary qualification risks.

A proposed inference state is (original suffix lengthr, observed suffix consumptionj, reversed-spelling automaton state, first up to two original suffix characters). To extend a writing action consumingk original characters, propagate k reverse source-character transitions. At the resulting leftmost position, normalize by

`1 + number_of_units * min(B,r_new) * epsilon + sum(weights of every available spelling rule)`.

The denominator includes alternatives whose emitted units do not match the observation. A background action has numerator epsilon and consumesk; a rule action is eligible only if its rule is an automaton output with spelling lengthk and matching observed emission; a literal action consumes one and must emit that character's declared literal value. Rule/background/literal collisions remain distinct paths. The old suffix calculations remain unaffected by extension to the left. Raw unit matching is against the remaining observation prefix's end, with composite emissions consuming their full observed code-point length.

Merge states only when these full source/context/availability features agree. Wildcard character extensions can then potentially be aggregated by sparse automaton/context transitions rather than alphabet-to-the-k enumeration. This claim needs proof and exhaustive tests, including whether the proposed automaton state is sufficient for every future extension/denominator. Add no beam pruning under an exact-evidence label.

## Qualification and practical limits before any corpus use

Freeze a source-free experiment on tiny alphabets, several positive-EOS order-two priors, short observations and bounded rules. Independently enumerate every original up toB*m and all its writing paths; compare complete observation evidence, source boundary factors, rule/background/copy collisions, total source normalization and expected action/availability counts. Include zero observation support and precision/resource limits. No true original length or word membership enters the algorithm. Verify likelihood derivatives/counts if an EM M-step will use the new evidence.

Exact evidence aggregates original strings and paths. A most probable path is not automatically the most probable original word. Whole-word posterior recovery/search needs a separate method; report finite-dictionary posterior mass and outside-dictionary residual mass explicitly rather than calling a Viterbi path a confident translation. Proper open support remains limited to the declared source alphabet and writing units: it cannot repair an unseen source character or unknown emission unit without a new model.

After arithmetic qualification, run a CPU resource pilot for actual alphabet/context/automaton state counts before GPU work. Worst-case state space may still be large. Preserve failures and exact-versus-approximate distinctions. The source prior remains supplied; no unknown-language solution follows merely from proper open-vocabulary evidence.

## Route back to unsupplied native mappings

A fixed literal substitution could replace copy identity in the same writing model, but hiding and inferring that substitution is a new scientific problem. Begin with small exhaustive known-source controls, check key/source renaming symmetries, ambiguous readings and refusal, then use a broader independent-source challenge. Existing E259/E260 hidden-key and E194 unknown-source failures constrain optimism. Positive historical abbreviation learning must not be presented as discovery of Voynich letter values.

Any useful method result may support a new internal paper version after the bounded stage, with frozen claims/provenance and plain-language explanation. Literature/novelty review, physical evidence and independent semantic predictions remain necessary before a decipherment claim or publication. No external contact/publication is authorized.
