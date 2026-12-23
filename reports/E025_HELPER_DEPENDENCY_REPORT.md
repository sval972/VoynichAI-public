# E025: default generation and manuscript diagnostics can be separated in principle

Completed 2026-09-20. [Protocol](../experiments/E025_helper_audit_protocol_v1.md), source manifest, dependency registry. Documentary source audit only; no Java compilation or generator run.

## Plain-language explanation

We checked the rest of the published program before running it. It keeps two different kinds of word collections: words it has generated itself, which help choose future words, and an embedded collection of real manuscript words, which checks how many generated words resemble entries in the manuscript.

The real-manuscript check runs even in the default mode. In the inspected code, its answers feed reporting counters rather than future word choices. That gives us a concrete route to disable the check while keeping the generation rules. We must still test the adapted program; reading code alone does not prove two executable programs behave identically.

We also found details that a simplified rewrite could miss. Random fallback chooses among distinct generated word forms rather than weighting them by how often they occurred. The default suggestion method uses the current page's counts, including an always-true condition that prevents an apparent fallback to document-wide counts. These behaviors will be preserved in a faithful reproduction.

The next step is now a small local build and repeatability test. This is preparation for comparing a proposed mechanism with the manuscript, not a decipherment or evidence that copying actually produced it.

## Source coverage and preservation

The same [first-party commit](https://github.com/TorstenTimm/SelfCitationTextgenerator/tree/a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7) is pinned. E025 acquired 21 additional Java files, 21 requests and 79,299 bytes; every Git blob matches the E024 tree. Together with E024, 31 of 35 Java files are available and reviewed for the dependency question. The three embedded dictionary files and MorphTester remain deliberately unacquired. No manuscript dictionary, external jar, generated comparison sample or new package was obtained.

The registry inventories all 31 source files, imports, 22 exact code anchors and full selected-symbol hit lists. Its scans are lexical and the call tracing is manual; they are not a formal Java dataflow proof. The omitted dictionary implementation's initialization side effects remain unaudited.

## Findings and implications

| Finding | Evidence and implication |
|---|---|
| Default statistics construct a manuscript checker | StatisticHelper initializes VoynichCanFollow unconditionally; every remember call invokes countGlyphGroup. Disabling optional configuration modes alone does not eliminate embedded data use. |
| Inspected membership result feeds diagnostics | VoynichCanFollow.isValid performs set membership. countGlyphGroup increments existsInVmsCount or existsNotInVmsCount. All observed uses of these counters lead through getVmsGroupPercent/vmsCountAsString to Config.saveGeneratedText. No generation consumer or RNG call appears along that diagnostic method path. |
| Generated-word memory is separate | validGroupDictionary is populated by seed/generated words satisfying the selected validity rule and complexity/origin conditions. This dictionary must remain intact. Removing all dictionaries would change the mechanism. |
| Optional modes really depend on manuscript data | VoynichCanFollow can constrain generation; StatisticCanFollow builds FollowMatrix from all three omitted word tables. An optional gallows branch also reads VoynichCanFollow. These paths must be unavailable in the restricted harness. |
| Default suggestions are page-level | Each TOP_TOKEN chooser checks map.size() >= 0, which is always true. Empty page maps return a fixed category default; the subsequent document-map fallback is unreachable through that branch. Preserve this behavior rather than changing >= to >. |
| Random fallback samples types | ChooserHelper copies groupDictionary.keySet and draws two indices. Stored occurrence counts do not weight these draws. This observation does not describe every source-selection mode. |
| Collection order matters | HashMap/HashSet iteration feeds random-index mapping and tied top counts. GlyphGroup hashes/equality depend on the string. Pin the runtime and test separate-process replay; do not sort maps in a port. |
| Auto seed is a fallback | StringUtil checks a complete signed-decimal string. Config parses Long then casts to int, otherwise Constants supplies 19. The string auto fails the numeric check; no automatic seed search is implemented along this default entry path. Oversized numeric inputs can overflow/cast; use small explicit seeds. |
| Currier setting is a code heuristic | Config switches to B if an initial source line contains ed. This is not a new classification of historical text. |
| No acquired source uses Log4j | All 31 Java files import only project or Java/Javax classes, and the Log4j/Logger lexical searches return no hits. The pom dependency may be unnecessary for the restricted direct-javac build. That remains a build prediction until compilation. |

## Candidate adaptation for the next study

1. Preserve all originals and create an exact, separately stored patch. In StatisticHelper remove the embedded-checker initialization and membership-counter call/body, and replace the manuscript-statistics formatter with an explicit disabled label. Keep generated-word maps, category statistics, suggestions and RNG calls unchanged.
2. Exclude embedded dictionaries, their matrix/graph utilities and optional validity implementations from compilation. Supply narrow fail-fast replacements for the two optional validity classes if necessary to satisfy Config/AbstractBaseGroupMorpher type references; constructing or invoking them must throw. Never return fabricated membership answers.
3. Pin curveline validity, page source chooser, slim morphology, top suggestions, pseudo RNG and explicit small seeds. Preserve inclusive thresholds, inactive source guard, page-map guards and collection ordering. No model-setting search.
4. Use an explicit project-local configuration and fresh output directory. Remove or bypass JNDI lookup in a labeled adaptation; forbid fallback include/replace configuration chains. Pin Java, encoding and locale; disable graph output. FileTools' URL import is unused in the inspected class; its output uses platform encoding and can overwrite paths. Config can print a saved message even after a false saveFile return, so verify output existence and bytes independently.
5. A restricted direct-javac build may need no downloaded libraries. Check random API/branch fixtures and repeated separate-process output before any native comparison. If two adaptations agree without the original embedded dictionaries, call it restricted-build replay, not exact reproduction of an unmodified original binary.

## Rights and limits

The repository root has an MIT notice. Newly read StringUtil.java additionally carries a modular design GmbH copyright/all-rights-reserved notice. Preserve both notices and the original source; do not describe external redistribution clearance as established for every file. This audit and any next local run do not publish source or contact authors. A future distributable package needs a separate provenance decision for that helper.

No output effect, manuscript fit, historical mechanism or language is established. The fixed seed and hand-set rules are externally manuscript-informed. Reserved validation/test text has not been used computationally. No GPU, Azure or background job is needed for the proposed bounded build.

## Verification and next step

Independent documentary checks recompute source hashes/Git blobs, source-set membership, anchors, selected-symbol hits, imports, acquisition caps and prior seals. No new numerical model/test suite was added. An initial registry write lacked its destination directory and failed before writing any result; creating the directory and rerunning the unchanged script resolved it. A Windows wildcard search was repeated using rg's file glob option. Neither issue changed source bytes or scientific outcomes.

The [E026 brief](../experiments/E026_design_brief.md) defines the next bounded build/replay question. Source audit and adaptation design are complete; compilation, output repeatability and benchmark readiness remain unverified.
