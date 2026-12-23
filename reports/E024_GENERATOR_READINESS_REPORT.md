_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E024: the original self-citation generator has explicit structure and unresolved reproduction requirements

Completed 2026-09-19 (local date). [Frozen source-audit protocol](../experiments/E024_generator_audit_protocol_v1.md), source manifest, component/readiness registry. No external generator has been executed.

## Plain-language explanation

We inspected the author's original copying program. It does much more than make random spelling changes: it chooses material from earlier lines, treats paragraph starts differently, controls several word families, limits repetitions and applies detailed symbol rules.

One especially relevant rule explicitly looks at the previous word's ending when proposing a new prefix. That makes this program worth testing against our boundary measurements. It does not mean that the output will necessarily match the manuscript, that this rule is historically correct, or that the original program is equivalent to a later paper's reimplementation.

We also found differences between comments and the inspected executable path. For example, the documentation advertises an automatic random-seed search, but the inspected code path parses a numeric seed or uses a fallback. A fair reproduction must follow verified code behavior and clearly label any changes.

The source is pinned and its license permits reuse with attribution. A suitable Java compiler is already installed. We still need to review remaining helper classes, isolate whole-manuscript dictionary comparisons and verify a bounded offline run before producing a scientific comparison. No GPU or Azure is needed for that preparation.

## Provenance and access

The first-party [SelfCitationTextgenerator repository](https://github.com/TorstenTimm/SelfCitationTextgenerator/tree/a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7) accompanies Timm and Schinner's *A possible generating algorithm of the Voynich manuscript*, Cryptologia 44(1), with online-first date recorded in the foundation bibliography. This audit concerns exact commit `a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7`, dated 29 November 2019, and Git tree `136fc26d399d25725e8e1aaa6adc100e4a66914d`.

Sixteen assets were retrieved within the frozen cap: commit metadata, complete tree metadata, README, MIT license, build descriptor, configuration and selected default-path Java classes. All available Git blobs and SHA256 values verify. Raw source stays in the ignored local cache. No executable, manuscript transcription, graph/image or generated comparison text was downloaded. The [publisher DOI](https://doi.org/10.1080/01611194.2019.1596999) was inaccessible through the web tool; the complete original paper was not audited. Repository behavior is not automatically identical to every paper version.

The MIT notice credits Torsten Timm (2019). Retain it with copied or adapted code; do not extend that license to unrelated manuscript images or comparison data. The full repository tree is metadata only, not proof every listed class was read.

## What the inspected default path does

| Component | Observed implementation | Research consequence |
|---|---|---|
| Entry point and initialization | `SelfCitationTextGenerator` loads configuration, initializes seed/statistics, generates lines and writes output | Initial material is included in output and statistics; separate seed material from subsequent generated text in any benchmark. |
| Initial source | Shipped configuration names a line from f103v.P.9 | f103 is in our main train metadata. The rule/seed selection is still externally manuscript-informed, not independently learned on our train split. |
| Source choice | `PageSourceGroupChooser` selects previous-page-region lines, nearby positions, paragraph-initial lines or statistical suggestions | It is not uniform global token copying; line/page structure is part of the model. |
| Mutation | `SlimGroupMorpher` selects add/remove, combine/split or repeated replacement with length and origin constraints | Operation labels are not output frequencies; failed attempts, retries, eligibility and trimming matter. |
| Glyph validity | Default `CurveLineCanFollow` constrains constituent glyph patterns and allowed word starts/ends | Its term token often means a within-word glyph group; do not confuse it with our blank-delimited token. |
| Previous-word context | `SlimGroupMorpher.choosePrefix` checks the prior word's dy-ending on the first prefix trial and selects q under a threshold | Direct cross-word structure is coded. This is a proposal-stage rule, not an unconditional 90% q-output claim. |
| Suggestions and repetition | Configuration names target shares for i/ol/dy families; entry code limits repeated categories and immediate word equality | These signatures are partly controlled by rules, so matching them alone is not an untuned success. Full suggestion-helper logic remains unread here. |
| Layout | Character-count line budgets, shorter paragraph endings, page lengths and trimming of proposed groups | Generated boundaries arise from code; do not reuse them as historical physical layout. |
| Randomness | Shipped seed is 19; pseudo mode wraps Java `Random.nextInt`, real mode uses `SecureRandom` | Exact reproduction needs the selected mode, call order, collection iteration and runtime pinned. The wrapper returns zero for a zero bound. |

The source contains hand-set substitution tables. Their presence is documented, but their full historical derivation and calibration were not reconstructed. No output effect or mechanism ranking has been measured in E024.

## Code/comment distinctions requiring faithful handling

1. `conf.properties` describes an automatic seed search. `Config` instead assigns a numeric parsed seed or `Constants.RANDOM_SEED_DEFAULT`, and the entry constructor calls generation once. No seed-search loop was found in the inspected path. The numeric parser/constants are pending helper review; this is not a claim about every release or app version.
2. Mutation and same-position selection use inclusive threshold comparisons. Do not silently replace these with assumed percentage probabilities in a port. Exact branch frequencies can be checked separately over the bounded integer draws.
3. The entry class declares `lastSourceGroups = null` and reads it in a guard described as preventing repeated source choice, but contains no later assignment to it. That guard appears inactive in this pinned source. Preserve behavior in a reproduction; a repair would be a separately labeled variant.
4. The configuration describes an extended morphology option, while the inspected selector instantiates `SlimGroupMorpher` through its default branch too. Do not invent an available implementation from the comment.

These observations are source-location anchored in the registry, not a claim that the authors' scientific conclusions are disproved. The earlier Rozanova-Temerev artifact gap remains unresolved; the original generator and a later reimplementation must not be interchanged silently.

## Execution and data boundaries


Config attempts a JNDI environment lookup before local/classpath properties. Output combines configuration/statistics comments and text unless separately requested. `FileTools` prints an existing-file warning but still opens that path for replacement. Any run therefore needs a fresh project-local working/output directory, explicit configuration, disabled optional graph output and bounded termination. No external process/network behavior should be assumed absent from helpers that have not yet been reviewed.

Optional validity modes explicitly use manuscript dictionaries/statistics. Those modes and diagnostic comparisons must be isolated from future training-only work. The default seed's folio membership was checked using the existing metadata only; no validation/test text was read for a new calculation. Published documentation and source rules remain external exposure, as in earlier studies.

## Readiness result and next step

Revision, license, default-path components and random API are identified. **Full execution/benchmark readiness remains false:** helper closure, dictionary isolation, deterministic full-program replay and an offline harness are still missing. This is not an unsuccessful copying experiment; no copying experiment was run.

The [E025 brief](../experiments/E025_design_brief.md) calls for a bounded completion of the source audit and controlled reproduction harness. Compile only after reviewing the remaining default-path dependencies. If removing manuscript-wide diagnostics is necessary, preserve the original and publish the exact local adaptation, with evidence that it cannot affect random choices or generated text. Use fixed numeric seeds, preserve all outputs and do not optimize settings toward current manuscript results. No comparison with reserved folios and no external publication/contact.

## Verification

The documentary verifier checks E023 and older seals, exact source/blob hashes, immutable revision/tree linkage, acquisition caps, every quoted code anchor, seed-partition metadata, document links and accessible explanations. This audit adds no scientific model/test count; the prior 198 tests remain the latest numerical suite. A console Unicode-print failure affected a local inspection script only; raw UTF-8 source hashes and fetched bytes are intact.
