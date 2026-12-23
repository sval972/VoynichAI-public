# E008: documented atomic units and matched length sensitivity

Version 1.0, frozen 2026-09-19 before manuscript conversion outcomes. Local prospective protocol, not external preregistration. Documentary sources and synthetic converter examples have been inspected. No E008 corpus conversion/length outcomes have been calculated.

## Plain-language explanation

We will convert the same already-selected passages into a documented notation that groups some typed letters into larger units. Every accepted conversion must recover its original spelling exactly. Then we will check whether our earlier beginning/end length patterns depend on counting typed letters rather than these grouped units. A reversible conversion preserves information; it does not show that its groups are the original letters or reveal meanings.

## Documentary choice and scope

One target representation: detailed STA1, without family coarsening or level regularisation. Use `STA-Eva_def.bit` for ZL (`Eva-`) and `STA-EvaT_def.bit` for IT (`EvaT`), pinned in `data/metadata/E008_documentary_sources.json`. These are two source-specific encoders for one target, not interchangeable tables. No new full transcription. Read only main-train rows for conversion and statistics; preserve existing E003 eligibility and six source/policy views. All original sources, parser, splits and E001–E007 artifacts remain unchanged.

Limit conversion to the plain lowercase policy tokens already accepted by E003. Select only rules whose complete input spelling is lowercase ASCII letters; reject every unsupported character and every incomplete conversion. Do not interpret or strip markup, braces, extension codes, apostrophes, uncertain readings, punctuation or unknown symbols in this converter. The original eligibility ledger retains all excluded loci and reasons. We make no full-IVTFF or full-EVA coverage claim.

STA codes are atomic two-byte identifiers. The published converter processes rules in decreasing input length, preserving table order for ties, replacing each rule's nonoverlapping matches left-to-right before moving to the next rule. Converted spans cannot be replaced again. This global priority differs from a left-to-right longest-prefix lexer in overlap cases; preserve the reference behavior, and retain the rule/source-line identity for each span. All rules are context-free within this scoped subset. Do not cross token boundaries. Uncertain-split/join decisions happen first under the frozen E003 policy; the unit converter then consumes the resulting tokens without changing those decisions.

## Correctness gates

Before corpus outcomes: test exact reverse decoding, atomic validation, unsupported-input refusal, tie ordering and non-cascading overlap behavior. Test every lowercase rule, deterministic overlapping/adversarial examples, exhaustive synthetic strings over `einr` through length 6, and 1,000 fixed-seed synthetic strings per source alphabet. No examples are sampled from manuscript holdouts.

Compile the pinned unmodified bitrans 1.5 C source using the installed MSVC compiler. Preserve compiler identity/command, source and executable hashes, compiler warnings and reference process logs. A missing-return compiler warning is a portability limitation: current successful reference output is a cross-check, not proof that the upstream C program is defined on all platforms. Require successful exits and exact output agreement for all synthetic inputs and every unique eligible manuscript token. Run subprocesses in dedicated project directories because bitrans removes its own default log at startup. Do not alter upstream code or execute package/repository install scripts.

For every corpus token require: complete coverage, nonoverlapping contiguous source spans, atomic known output codes, decode(encode(token)) exactly equal to original token, and reference-output equality. Also independently reconstruct the complete original policy token sequence and its per-locus count. Unknown or mismatched cases go into a failure ledger; any failed gate stops length interpretation. Preserve the failed run, repair under a new version, and do not drop inconvenient tokens silently.

Spans refer explicitly to offsets in the policy-normalized token, not to image pixels or raw IVTFF byte coordinates. Preserve source hash, original locus/line identity, policy and original spelling to keep that distinction auditable. No new image alignment is claimed.

## Outputs and registered comparisons

Save all six eligibility inventories; all accepted tokens with exact STA code sequence and input spans; unique-token reference inputs/outputs/logs; per-locus and per-folio metrics; mapping inventory, source/code/protocol hashes, environment and runtime. Keep zero and negative results.

For each view report eligible loci/groups/tokens, input codepoints, output units, unit/codepoint ratio, changed-length token fraction and observed unit inventory. Do not interpret serialized STA byte length as unit count.

On exactly the same accepted loci, compare EVA and STA length contrasts: first token minus mean interior token length, and last token minus mean interior token length. Use a per-locus mean as the direct descriptive comparison with E002/E003 and an equal-physical-folio mean as a sensitivity. Report STA-minus-EVA paired deltas for both endpoints and both weightings. No resampling interval, significance test, learned segmentation, entropy, language inference, model fitting or corpus-size re-selection. These are different measurement scales; a changed number alone is expected. Sign reversal or preservation is the interpretable registered qualitative diagnostic, within this selected sample only.

All three IT policy views must match exactly. Reconstruct existing E003 codepoint contrasts and E006 coverage totals; do not overwrite their verification outputs. Keep witnesses separate, and do not describe native-source disagreement as solely an encoding effect.

## Interpretation and resource limits

A successful reversible map establishes an auditable representation, not historical glyph identity. The mapping inventory was designed with knowledge of the manuscript by its author, so it is external prior knowledge rather than a transcription-neutral model. Generated STA strings need not be canonical encodings: distinct sequences such as a composite versus its components may decode to the same EVA string. A future predictive experiment must define normalized probability on the same observable target, including all preimages or canonical constraints; naive per-unit losses are not comparable.

Review the recent units preprint as prior art; its results are published claims, not independently reproduced here. Log exposure to its aggregate results and source-page examples separately from our untouched main-holdout analyses. No paper/decipherment novelty claim.

Expected local CPU runtime under two minutes and artifacts under 25 MB, with no GPU/Azure. Finish verification, report with plain-language explanation, source/rights notes and local commit before considering a new experiment. If usage is low, stop at that milestone instead of starting the next study.
