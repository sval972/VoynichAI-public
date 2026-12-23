# E025 design brief: bounded original-generator reproduction preparation

Prepared after E024. Freeze source-completion and execution limits separately before work.

## Plain-language explanation

We have the original author's algorithm, but have not run it. Review the remaining helpers, make a repeatable local build and check that repeated runs agree. Keep any modifications explicit. A successful run will establish a usable comparator, not a reading of the manuscript.

Use the same pinned repository commit. Complete needed code/dependency metadata within new bounded caps; avoid whole-manuscript dictionaries and optional full-corpus comparisons. Inspect the actual helper use before deciding whether a default-path build can omit those diagnostics. Preserve original files; any adaptation must have exact patches, provenance and a narrow assertion about unchanged generation. Do not silently port thousands of lines or substitute a simpler copying algorithm.

An explicit local Java 8 compiler is available. Compile into a project-local directory, pin runtime/dependency hashes, use isolated new output paths and deterministic numeric seeds. Disable optional graph output and any source-wide dictionary comparison. If relevant code depends on full-manuscript inputs during generation, stop rather than leak held-out information. Review configuration lookup and file paths before execution; no network is needed by the intended harness.

Before a comparative experiment, test random-number and bounded-branch semantics, repeat full outputs in independent processes, retain raw output versus parsed generated lines, and exclude the initial source line from scored generated-only text. A published generated sample, if bounded/pinned and acquired prospectively, may serve as a reproduction target rather than a tuning target; a mismatch must remain a documented failure. Fixed small seed/run caps, timeout and storage expectations must be specified in the protocol. No current Voynich statistic or holdout is a fitting objective.
