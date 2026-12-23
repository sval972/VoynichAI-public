# Six-block review - Why the models miss similar neighbors

## In plain language

The stronger spelling model still makes too few neighboring
words that differ by one sign edit. Giving it the correct
familiarity label for every slot helps but leaves that miss.
Linking alternate word pairs raises the rate. Linking every
neighbor barely improves held forecasts over the alternate
pairs and still leaves the rate low in both transcriptions.

All three checks concern manuscript structure. The models
receive word widths and line positions. These experiments
establish neither a way to read the words nor the physical
status of the recorded spaces.

## Decisions

- Retain the persistent adjacent-edit deficit under supplied
  labels. The exact cross-line repeat screen stays open.
- Park refinements to disjoint versus every-step centered
  links at the current mixed spelling marginals. Neither
  matched the local rate, and increasing coverage produced
  very little added held forecast value.
- Finish the frozen endpoint-label decomposition when it is
  qualified and within allowance. It can show whether the
  miss extends outside the stock supported by these links.
- Keep the existing evidence for within-line effects distinct
  from the unresolved structure shared between different lines.
  Reassess where the remaining deficit lies before another
  generation experiment. Protect closed source scopes.

[Supplied labels](E1886_FAMILIARITY_CONDITIONED_RECURRENCE_REPORT.md) |
[Disjoint pairs](E1887_LOCAL_PAIRS_AT_MIXED_MARGINALS_REPORT.md) |
[Every-step chain](E1888_ADJACENT_CHAIN_AT_MIXED_MARGINALS_REPORT.md) |
[Endpoint protocol](../experiments/E1889_ADJACENCY_BY_ENDPOINT_FAMILIARITY_PROTOCOL.md)
