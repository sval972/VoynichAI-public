# E014 design brief: does abbreviation choice depend on neighboring context?

Draft after the completed E013 numerical and independent verification round. Not a frozen protocol.

## Plain-language explanation

Abbreviated historical words show stronger neighboring-edge association than the corresponding expanded words in E013. But this might happen simply because some words tend to appear together and have particular abbreviated spellings. We should test whether the specific choice among different abbreviations for the same expanded word matters beyond that.

## Bounded conditional randomization

Keep E013's accepted word occurrences and conservative runs fixed. Group occurrences by exact expanded reading; compare observed abbreviated spellings with shuffled assignments of those same spellings among occurrences of the same expanded word. This preserves the expanded word sequence and each group's abbreviated vocabulary/counts. A second fixed scheme should also condition on original page-event occurrence, to limit page-level confounding. Never pool on merely printed page labels.

Before inspecting support counts or outcomes, freeze a minimum mutable-cell/occurrence gate and a bounded number of references. Groups with one abbreviated form cannot change. Preserve all failed support and singleton groups. Use full token assignments, not independently shuffled first and last letters, so word structure and the start/end relationship remain intact.

Use raw edge MI as the registered endpoint with full pair counts for all randomizations; do not silently substitute E013's within-run-corrected statistic. Since selection and run structure stay fixed, this is a conditional diagnostic of variant placement. Page conditioning still leaves line/position/length influences; global conditioning retains page confounding. Neither reference is a historical causal experiment or proof of grammar. Save mutable support, assignments, joint tables and all references; independently reconstruct them. No new Voynich model, transcription, holdout, source acquisition or context search.

Finish a plain-language report and preservation checkpoint before the next phase. No Azure/GPU is expected. This work can help separate lexical sequence effects from choices about how words were written, without proposing a decipherment.
