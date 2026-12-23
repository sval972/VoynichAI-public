# E026: a reproducible restricted version of the published generator now runs locally

Completed 2026-09-20. [Frozen protocol](../experiments/E026_build_protocol_v1.md), run manifest, [independent validation](../results/E026/v1/validation.json). Original commit a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7. This is an adapted default-path build, not an unmodified-binary reproduction or manuscript-fit experiment.

## Plain-language explanation

We now have the original author's copying program running repeatably on this computer. We kept its word-generation rules, including quirks found in the source audit, while disabling a separate check against a built-in collection of real manuscript words.

Running the same random seed twice produced exactly the same output. A different seed produced different text. As a further check, adding an artificial counting operation changed the diagnostic report but left every generated line unchanged. This supports separating those reporting checks from generation in these tested runs.

This is a practical milestone: we can now compare a concrete published explanation with the manuscript using our existing measurements. It does not show that the explanation fits, that copying produced the manuscript, or that any words have been translated.

## Build and adaptations

Both builds used the explicit local Oracle Java/Javac 1.8.0_421 toolchain, English/US, UTC and UTF-8 settings. Executable, JVM, runtime-library and compiler-library hashes are recorded. Direct compilation succeeded without Maven, Log4j, new packages or network acquisition. Each build compiled 30 Java files: 25 unchanged upstream files, two narrowly adapted upstream files, two fail-closed optional-mode substitutes and one local fixture.

The original and adapted files, complete unified patches, MIT license, StringUtil notice and compiled classes remain in the ignored local `data/processed/E026/v1` tree. Versioned hashes identify every file. Do not redistribute the mixed-notice helper without resolving its provenance.

Only these upstream implementations changed:

- StatisticHelper no longer initializes the embedded manuscript checker. The primary membership counter method is a no-op and its report explicitly says disabled. Generated-word dictionaries, category statistics, suggestions and RNG calls remain intact. The sensitivity build instead counts word-length parity and labels those counts artificial.
- Config requires the isolated working-directory configuration. JNDI, classpath fallback and include/replace indirection are unavailable. The rest of configuration and generation code is preserved.

Optional manuscript/statistical validity classes fail on construction. The actual embedded dictionaries and their matrix/source-graph utilities are absent. The default curveline/page/slim/top/pseudo configuration is unchanged; numeric seed is 19 or 55. Original >=0 page suggestion guards, map iteration, threshold comparisons and inactive source guard remain intact.

## Registered outputs

| Run | Seed | Total lines | New lines after seed display | New-word tokens | Check |
|---|---:|---:|---:|---:|---|
| Primary | 19 | 1,200 | 1,199 | 10,823 | Canonical restricted output |
| Primary | 55 | 1,200 | 1,199 | 10,468 | Different generated text |
| Fresh-process replay | 19 | 1,200 | 1,199 | 10,823 | Complete raw file byte-identical to primary 19 |
| Artificial diagnostics | 19 | 1,200 | 1,199 | 10,823 | All text identical to primary 19; diagnostic bytes differ |

These counts describe the engineering fixture, not a statistical fit score. Raw output includes configuration/diagnostic comments. Parsed complete text and generated-only text are saved separately; no source line is scored as a generated prediction. Two selected seeds do not estimate a seed-population distribution.

The original initialization deserves care: it stores all 11 source words internally but displays only nine in the first output line. That line is 59 characters despite a configured maximum of 55 because the original trim loop tests the current length before appending the next word. We preserved this behavior. Excluding the first displayed line does not erase the influence of any of the 11 initialization words.

## Independent verification

All 512 fixture values (256 per build) match an independently implemented 48-bit RNG and bounded-rejection calculation, including the wrapper's zero-bound behavior; each seed pair exercises 20 rejected internal draws. The calculation follows the [Java 8 Random specification](https://docs.oracle.com/javase/8/docs/api/java/util/Random.html). Seven additional checks per build verify blocked optional constructors and numeric-string parsing.

The verifier also checks every source/output/class/patch hash, unchanged source bytes, the limited scope of the two adapted methods/classes, exact configuration differences, first-line trimming, all parsed lines and token counts, replay equality, seed differentiation and all earlier research seals. It does not execute a new generator run. Prior scientific model tests remain at 198; the fixtures here are additional engineering checks, not new manuscript tests.

Two initial verifier failures were preserved: deletion of an import left a blank-line mismatch in a source comparison, and Windows parsed-text CRLF differed from expected LF. The verifier now compares nonempty lines outside registered adaptation bodies and universal-newline parsed text, while retaining exact file hashes and raw replay-byte checks. No source adaptation, generated output or random seed changed; no generation rerun was needed. See verification adjustment log.

Both compiles took about 1.25 seconds; the four full runs took 0.53-0.66 seconds each. The ignored working tree occupies 721,139 bytes, with versioned outputs additional. The compiler emitted an unchecked-operations note for the original SlimGroupMorpher; it was retained without modifying that class. All registered process and size limits passed. No active process remains.

## What this establishes, and what remains open

Restricted-build repeatability and the registered diagnostic sensitivity check pass. Agreement is limited to these adaptations, seeds and runtime; it is not a formal equivalence proof or a comparison with the author's published generated sample. Embedded dictionary initialization remains unaudited. Neither this output nor its resemblance to manuscript spellings constitutes semantic evidence.

Main validation/test text remains unused computationally. No model fitting, statistical benchmark, GPU or Azure resource was used. The initial seed and fixed rules are externally manuscript-informed, so this comparator must not be called independently learned from our training partition.

Next: [E027 matched comparison brief](../experiments/E027_design_brief.md). Use frozen existing measurements and matched sampling to ask which joint signatures this generator reproduces, rather than searching parameters for a visually convincing output.
