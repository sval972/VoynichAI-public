_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E024 design brief: published mechanism implementation readiness

Prepared after E023. This is a source/code audit brief, not an instruction to execute unreviewed external software or assert a historical mechanism.

## Plain-language explanation

A copying program is one possible explanation for some manuscript patterns, but the rules must be precise enough to test. Inspect an original published implementation before comparing its output with the manuscript. Record what it copies, how it changes words, how much randomness it uses and whether it relies on manuscript words as seeds. A convincing-looking generated page is not proof of historical copying.

Prioritize the first-party Torsten Timm SelfCitationTextgenerator repository already recorded in the foundation bibliography. Pin a commit and audit relevant primary paper/documentation, exact algorithm and license. Determine language/runtime, required input, randomness, output layout, parameter selection and source-derived constants. Distinguish original implementation from the Rozanova-Temerev reimplementation whose paper-named driver was unavailable at the cited repository revision. Do not silently call one a reproduction of the other.

Freeze a bounded acquisition plan before collecting files; read only needed metadata/documentation/algorithm files, no new full manuscript corpus or holdout computation. Keep raw third-party files ignored/local and preserve license distinctions. Do not run external code until its file/network/process behavior and dependencies are reviewed. If the original platform is unavailable, specify a small independently testable port or defer execution; do not claim platform equivalence from appearances.

