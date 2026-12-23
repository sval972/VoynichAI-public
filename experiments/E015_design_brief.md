# E015 design brief: matched-window structural benchmark

Draft after E014 verification. Not frozen or executed.

## Plain-language explanation

We now have a traceable historical abbreviation control, and we know that word identity preserves much of its neighboring-edge pattern. The next step is a fairer direct structural comparison with the Voynich training text: use the same number of short, contiguous word windows and apply the same measurements. A large difference would constrain simple explanations; a resemblance would still not identify a language or translation.

## Proposed bounded comparison

Freeze a small matched-window protocol using only the existing six native training views, reversible EVA/STA unit views, and E013's paired historical runs. Use fixed short word-window lengths and two common sample budgets, with the same sampling indices for paired historical levels and unit views. Do not concatenate across source runs or invent original line boundaries. Predeclare minimum sample support and preserve failures.

Use a small fixed diagnostic set: local within-word conditional uncertainty, distinct-word fraction, and raw/within-window-reference corrected edge MI. Preserve sufficient counts, every sample index and deterministic reference seeds. Match nominal word/window/edge counts, while explicitly acknowledging unequal alphabets, character totals, genres, source-selection policies and independent works. Conditional resampling ranges are not historical confidence intervals.

Historical combining marks need a reversible unit sensitivity alongside exact Unicode codepoints. A simple explicitly defined base-plus-following-marks grouping could test whether separate marks drive the result, without claiming these groups are historical letters or full Unicode grapheme clusters. Inspect the definition before freezing, not the resulting statistics. EVA/STA already provide a native unit sensitivity. Keep all alternatives, not just the closest match.

No more context-model expansion, source downloads, language selection, glyph corrections or Voynich holdout use. This returns the verified historical controls to the target problem without claiming an abbreviation-only cross-manuscript causal effect. Complete independent reconstruction, accessible report and preservation checkpoint before another study. GPU/Azure should not be needed.
