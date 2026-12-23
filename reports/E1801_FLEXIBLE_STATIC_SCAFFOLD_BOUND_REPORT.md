# E1801 — Flexible one-site families still fail under the ZL word law

## In plain language

The previous scaffold model made one fixed choice about how
to allocate word probability to spelling families. We removed
that choice. The new comparison gives each one-site family
any internal word probabilities that can preserve the fitted
overall vocabulary. It uses limits that every such process
must satisfy.

The relaxed model cannot match all three rates under the ZL
word law, in either sign representation and after every group
deletion. The full IT comparisons remain open. Both readings
use the same observed triples, so this difference comes from
the fitted reference laws. Next count how often two edit
relatives of a word are themselves more than one edit apart.
A shared one-site family cannot generate that configuration.

## Frozen evidence

**UNRESOLVED_FLEXIBLE_STATIC_SCAFFOLD**, byte-identical
**AUDIT_PASS**. All archive, support and marginal checks pass.
Every numerical nomination completed. The panel counts include
the full sample and 36 deletions.

| Witness and units | Full result | Certified joint obstructions | Open panels | Certified gap range |
| --- | --- | ---: | ---: | --- |
| ZL EVA | Joint obstruction | 37 | 0 | [.000161,.002033] |
| ZL STA1 | Joint obstruction | 37 | 0 | [.001930,.003687] |
| IT EVA | Open | 0 | 37 | No certificate |
| IT STA1 | Open | 2 | 35 | [.000000294,.000010152] |

No two-rate projection separates. The full ZL separating gaps
are .001448 in EVA and .002964 in STA1 after all target
tolerances, rounding and the numerical guard. Both directions
have a negative double-edit coefficient. IT STA1 certifies
only the f32 and f36 deletions. Open panels give no constructive
model. The bound covers one-site states preserving the same
marginal in each component. It does not cover shared states
with wider supports or resolve historical units or meaning.

All four exact derived and authored TRAIN passes are closed.
Producer 24.66 seconds and auditor 45.58 seconds, under 144 MB.
[Protocol](../experiments/E1801_FLEXIBLE_STATIC_SCAFFOLD_BOUND_PROTOCOL.md)
and closure.
