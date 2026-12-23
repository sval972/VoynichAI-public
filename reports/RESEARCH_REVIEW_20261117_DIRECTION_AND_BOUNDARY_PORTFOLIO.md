# Portfolio review — Whole-word spelling and recorded word divisions

## In plain language

Word predictions improved when a model could prefer one fragment
order over the reverse. That held with the documented groups and
a different vocabulary of frequent substrings. The unfamiliar
frequency model missed one benchmark, and neither grouping model
accounted for exact repetition. When the original spaces were
removed, the documented fragments still allowed every recorded
division in a shortest split. The frequency fragments ruled out
49 recorded splits and pruned more possible gaps. Too few lines
had matching pruning counts for the planned narrower comparison.

The next study tests a vocabulary that learns from recorded
training spaces, by favoring pieces that occur inside words
instead of crossing their edges. The same fitted vocabulary must
retain useful constraints on cuts and make good complete-word
predictions. The original documented and frequency vocabularies
will remain benchmarks at the same type count by length.

This is a test of particular data and rules. The result so far
isolates a narrow joint property of the documented units and
constrains the tested frequency model. Physical writing units,
historical causes and meaning stay open.

[Direction under both inventories](E2137_DIRECTION_ACROSS_DICTIONARIES_REPORT.md) |
[Recorded word mask comparison](E2138_DICTIONARY_BOUNDARY_COMPATIBILITY_REPORT.md) |
[Next protocol](../experiments/E2139_BOUNDARY_AWARE_DICTIONARY_PROTOCOL.md)
