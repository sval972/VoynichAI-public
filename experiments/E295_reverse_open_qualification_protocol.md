# E295: exact open-source spelling-evidence qualification

Prospective prepared before any execution; select/register only after E294 is complete, independently audited and sealed. Existing E295 draft and E294 architecture/proof notes remain preserved. This study verifies a supplied writing/source model, not historical adequacy, word recovery, unknown glyph values, language identity or Voynich meanings.

## Fixed model and mathematical target

Canonical source is a supplied positive-EOS order-two Unicode model over alphabet(ab), alpha1/10, separately trained on each of two declared artificial word-count fixtures. Preserve the qualified UnicodeEOSWordSource unchanged. Every writing action emits at least one code point and consumes1..B originals: literal copy weightone, wildcard unit/consumption weightepsilon, and every available matching-spelling rule with its declared positive rational weight. Full denominator is1+M*min(B,remaining_original_length)*epsilon+sum(all_available_rule_weights), including nonmatching emissions. Literal/rule/background collisions are separate labelled paths.

The reverse implementation retains original-suffix length, observation-suffix consumption, reversed-spelling automaton state and first up to two original-suffix characters. Original forward source factors are resolved during reverse construction, with exact empty/one/two-character EOS/BOS boundaries; no separate normalized reverse language model is substituted. Compatible originals are bounded by B*observed_length because every emission is nonempty; this is not a supplied true original length. No word list, beam, maximum path, deleted action or target answer narrows evidence. Exact Fraction arithmetic is required; no floating source/rule probabilities or underflow-as-zero fallback.

Inference returns complete evidence, canonical-length posterior, expected rule/background/literal choices and opportunity-context counts. It explicitly returns no whole-word mode. Finite dictionary/word-mode recovery is outside this study. Exact evidence and moments do not establish a globally optimal learned model; no fitting occurs here.

## Complete declared controls

Artificial source counts are {a:7,b:2,ab:4,ba:1,aab:3} and {a:1,b:6,bb:5,aba:4,baa:2}. The first four channel cases are the unchanged E285 units/rules/rational weights/backgrounds, B=2. Include every observation over abxy through lengththree:85 each,680 source/channel observations. Add B=3 overlap case with units(x,xy,xx), rules(a→x,ab→xy,aba→xx,ba→x), weights(1,2,3,4), epsilon1/5; observations('',a,ab,x,xy,xx), both sources. Total692 observations,70,048 exhaustive original probability/path terms. Every original over ab through B*m is enumerated independently, including empty.

Sixteen scientific unit tests cover empty and short-word boundaries, three-way path collisions, every failure-link output through binary lengthsix, nonmatching denominator alternatives, nonuniform forward source factors through lengthsix, Unicode/composite emissions, moment-disabled equality, zero support, both state caps, invalid input models, positive normalized source rows, action/consumed-length conservation and no word-mode claim. Exact reverse/forward source products are saved for254 original words (both sources, all binary words through lengthsix). Truncated source mass is not renormalized: check its residual is bounded by the positive-EOS tail bound.

Producer preserves each complete observation and its exact moment vector. Progress saves every25 observations, with final frozen records before derivative checks. Scientific record hashes, code, declared fixtures/protocol and Python runtime are bound. An exception/time cap leaves incomplete outputs and gates unscored; original failed code/logs are retained before any amended version. No automatic restart or relaxed tolerance after seeing results.

## Independent forward reference and derivative checks

The separately frozen reference reconstructs padded forward source count tables and explicitly enumerates all original strings and compatible forward labelled writing paths. It imports no reverse producer, automaton, source-potential or state-merging routine. Check all692 exact rational evidences, full length posteriors, every opportunity context and rule/background/literal moment; exact zero support must agree. Verify action counts and consumed-length conservation, moment-enabled/evidence-only equality, all254 source boundary products, normalized source rows and positive-EOS tail bounds. Same declared artificial inputs/internal authorship are not external replication.

For every rule in the first four channel cases and both sources, check observations(a,aa,x,xx,xy). Preserve all70 potential score records; structurally unsupported cases remain unsupported. On supported cases compare expected chosen-rule count minus opportunity-normalization term with central differences in log evidence, step1e-5 and absolute tolerance1e-6. Each perturbed weight is the exact rational encoding of lambda*exp(±step). The independent verifier enumerates both perturbed probabilities; finite differences are approximate, while main evidence/moment equalities remain exact. No new optimizer/M-step or source fitting.

## Frozen predictions and resources

1. All16 fixtures and692 complete observations pass exact independently reconstructed evidence/moment equality within action100,000 and growth1,000,000 state caps per observation.
2. All254 source boundary/tail and every action/consumed-length conservation check pass, including zero, overlap and collision controls.
3. All supported derivative scores are within1e-6 and evidence-only/moment-enabled probabilities agree exactly. Do not report unsupported scores as passed numerical checks.
4. Operational gate: producer elapsed numerical/record time<=300seconds, peak working set<1GiB, all state caps respected. Independent audit has900second mathematical cap (global prior-hash checking after all mathematics reported separately by total time). A resource/time failure does not become zero evidence or permission to extend the scientific budget.

Local CPU only; expected several minutes producer plus several minutes reference audit, outputs<100MB, no GPU/Azure justification. Notify before launch with actual duration/storage/checkpoint plan. Use actual-PID storage guard; stop on new physical storage event and inform human. All caches/temp/results here. No native/historical/protected data, downloads, source renaming, known-answer decoding, reset, publication or external contact. A success permits a separately registered resource pilot with realistic alphabet/context/rule state counts; it does not yet permit adopting native meanings or broad historical fitting.

## Plain-language explanation

**Question.** Is the proposed calculation correct when possible words are not restricted to a dictionary?

**Approach.** Compare it with a slow method that lists every possible short original and every way it could produce the observed spelling.

**Findings.** None yet; this protocol is frozen before execution.

**Limitations.** The examples supply letter identities and a language model. A passing calculation is not a translation, and realistic computation costs still need measurement.

**Next step.** Run this qualification after E294 is audited, then decide from the result whether a practical resource pilot is justified.
