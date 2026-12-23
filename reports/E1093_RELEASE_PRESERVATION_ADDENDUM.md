# E1093 release handling — explanatory addendum

23October2026. The original E1093 report, frozen code, fixture bytes, original
returns and report seal are unchanged.

**Question.** How were the exact newline fixtures preserved after release lint
failed, and did that affect the four console trials?

**Approach.** Retain the failed private lint capture and original local commit.
Inspect diagnostic paths only. Both diagnostics concerned the owned edge.bin
fixtures whose deliberate newline bytes were being treated as ordinary text.
Add results/E1093/v1/owned/.gitattributes with narrowly scoped binary/no-whitespace
attributes. Change no fixture bytes, frozen analysis code, root attributes or
Git LFS rules. Run new private staged lint and check the original release diff
with those scoped attributes, then commit the attributes and passing records
before the launch gate and all four real-console trials.

**Findings.** The first release orchestration incorrectly proceeded to commit
after lint returned2. That failure and commit are preserved, without history
rewriting. The corrective staged check and original-release diff check both
passed. All four first console outputs subsequently passed both whole-output
validators. The handling correction did not normalize any test bytes or repair
a source receipt. E1092 remains original partial/unassessed.

**Limitations.** A clean Git diff is an artifact-handling check, not scientific
or source truth. The actual console result is supported by the separately sealed
four complete returns, exact byte/scalar checks and process/runtime bindings.
The scoped attribute file is not an added data-processing transform.

**Next step.** Check each dependent command's terminal status before staging or
committing, retain failed captures and exact bytes, and use scoped binary
attributes prospectively for byte-oracle fixtures. Continue the qualified output
helper only within a separately registered fixed future scope. No E1092 replay,
source/holdout admission or Voynich reading follows.
