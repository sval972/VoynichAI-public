# E1046 — Separate corrected release before source execution

**Question.** Could the qualified release freeze both nested input descriptors?
**Approach.** The original freeze tried to collect dependencies after writing its
configuration. **Finding.** A flat-descriptor assumption raised KeyError before
the freeze record existed. The original configuration, modules, qualifier result,
failed log and guard remain unchanged. Original code_freeze.json stays absent.

**Correction.** New v2 modules flatten the nested descriptor collection, retain
and verify the original configuration, and use a separate qualification root,
qualification output, freeze path and freeze guard. Partition/count algorithms,
keys, forecasts and input identities are unchanged. **Limitations.** This is a
pre-source release error, not a grouping result or an original source-stage
partial. No source grouping ran. **Next step.** Qualify the corrected namespace
before its first freeze and source run; teach staging/checkpoint tools the explicit
v2 freeze path without creating an alias at the missing original path.
