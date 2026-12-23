# Packaging26.3 analysis-tooling identity

19 October 2026. Operational preparation, no source-metadata selection yet.

## Plain-language explanation

**Question and approach.** Which exact filename-parser tooling would a new
registered compatibility experiment use? We copied and hashed the already
provided packaging26.3 non-bytecode files and its raw METADATA/RECORD, checking
Name/Version with two header-reading methods. No package was imported and no
source code body was semantically reviewed or executed. Every new copy is inside
the project; the existing bundled installation remains unchanged.

**Finding and limits.** This preserves current analysis-tooling bytes, not a
signed publisher or original-wheel/OS attestation. It does not select an
alternative safetensors file or change the LR162 negative/E862 audit.

**Next step.** Register the explicit conservative tag-selection method, then
qualify packaging parsing against an independent parser on synthetic filenames
before any alternative source candidates are evaluated.
