# Six-block review - Whole pieces, fragments and line position

## In plain language

Whole familiar words and fragments from longer words helped predict
different unfamiliar endings. Combining them improved forecasts in
both transcriptions. The mixture still produced too few unfamiliar
IT endings with a possible whole-word split. The same forecast also
helped on body words of matched widths. The additional benefit at
line endings was clearer in IT than in ZL.

## Decisions

- E1868 isolates complementary spelling support at identical cut
  widths. Whole components help where the ending can be split into
  complete familiar words. Proper edges help substantially even
  where that split is impossible. Neither branch wins overall.
- E1869 uses a fixed equal choice between the two branches. It
  beats both without seeing the target's split status. It misses
  complete-split generation in IT despite matching final novelty.
  Keep the forecast and its remaining calibration limitation.
- E1870 removes separate role tuning and matches literal and STA1
  widths on the same page. Gains extend to body words in both
  witnesses. The final increment passes only IT. A stronger
  secondary whole-component final tendency is sensitive to matching.
- E1871 tests central omission from one parent versus independent
  edge selection from the same longer stock. It preserves exact
  single-edge marginals and measures the capacity of known
  parents. This tests a new mechanism without enlarging the
  cut-count or mixture grid.
- Keep native inverse work parked. The intact historical result
  shows why better fusion scores require separate boundary
  evidence. All reused pages remain excluded from TRAIN design.

[Complementary components](E1868_WHOLE_WORD_VS_EDGE_FRAGMENTS_REPORT.md) |
[Fixed mixture](E1869_MIXED_WHOLE_AND_EDGE_REPORT.md) |
[Role comparison](E1870_ROLE_SPECIFIC_MIXED_SPELLING_REPORT.md) |
[Next protocol](../experiments/E1871_SAME_PARENT_MIDDLE_OMISSION_PROTOCOL.md)
