# Six-block review - Fusion forecasts and missing-space recovery

## In plain language

Three recent studies asked whether joining familiar words helps explain
unfamiliar Voynich endings and whether the same method can detect a space
removed on purpose. On TRAIN, the joining model gave better forecasts
for unfamiliar line endings than the spelling model and the model that
only joins sequences seen together. In a known historical edition it
recovered almost every accepted cut when a space was removed deliberately.
The separate reused-page evaluation also favored the joining forecast.
This narrows a useful spelling mechanism to test, but we still have no
verified example of a real Voynich space missing from the transcription.

## Decisions at this boundary

- E1859 changes the complete-word forecast comparison. FUSE improves
  novel-final prediction and matches novel-final frequency. Adjacent
  one-edit neighbors and exact repeats across line roles are still too
  scarce in generation. The observed word lengths and roles were supplied.
- E1860 establishes a known-answer instrument in the two forms of one
  edition, with matched plausible negatives. This shows recovery under
  a specified intervention and does not measure native boundary precision.
- E1861 closes the exact reused-EVA transport. Treat its findings only as
  reused evidence. They do not enter TRAIN choice, fitting or decision.
- E1862 was selected and documented before any E1861 reused intake.
  It compares full-line laws with and without local edit dependence,
  keeping the complete single-word marginals fixed. Both full-size
  owned phases qualified, along with exact small-case normalization
  and independent graph and sampler checks. Execute the single
  frozen TRAIN experiment at the start of the next cycle.
- Keep native inverse and broader page dependence parked at this
  boundary. Known-answer recovery does not establish native positives.
  A page component is only justified against the specific residuals
  left by the current local comparison.

Each frozen study preserved its independent audit, negatives and access
closure. The E1862 native budget allows 480 seconds, 768 MiB working
memory and 16 MiB output per phase, with per-fold and per-cohort progress.
No certified intermediate breakthrough or recovered Voynich reading.

[Forecast](E1859_COMPLETE_FUSION_FORECAST_REPORT.md) |
[Known-answer recovery](E1860_KNOWN_MISSING_SPACE_RECOVERY_REPORT.md) |
[Reused transport](E1861_REUSED_COMPLETE_FUSION_REPORT.md) |
[Preselection](../experiments/20261108_POST_E1861_TRAIN_PRESELECTION.md)
