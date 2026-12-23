# E1216 — Local stopping can create a word-end advantage

## Plain language

The manuscript's word-end advantage could be taken to mean that a writer
picked a length before beginning each word. We tested whether that step
is necessary. We used two known shelf rules that build a word one glyph
at a time and stop using only current information. We grouped the
finished words by length and gave both rules the same mix of lengths
for the comparison.

The rule with no age counter gave an advantage to counting back from the
word end. The original shelf, which does track how many glyphs it has
emitted, gave a small advantage to counting forward from the start.
So an end-distance advantage can arise even when a process does not
choose the final length up front. The next question is whether the
established manuscript spelling and stopping model can account for the
observed size of the advantage under the same diagnostic.

## Result

Freeze `fc92815635`, `AGE_FREE_ONLY`, independent `AUDIT_PASS`.
The shared completed-length mix used lengths 6, 7 and 8. Both laws
were evaluated on the identical position window and their exact
population conditional tables.

| Law | END over START | END over POOLED | START over POOLED |
| --- | ---: | ---: | ---: |
| Original shelf | −.010870 | .021637 | .032507 |
| Matched age-independent law | .030400 | .038161 | .007761 |

Units are bits per differing glyph. Both laws have the same expected
neutral-start length and local event counts before conditioning, as
in E1186. Their different conditional signatures remain after matching
the finished-length mix. The age-independent law's result meets the
fixed directional criterion and supplies a concrete counterexample to
the necessity of advance length selection.

The kernel is an external documentary fit with f7 exposure. This is
one neutral-start word under each law, with no line layout and no
new manuscript inputs. Population full tables and the native
separable estimates address related but different quantities. The
effect sizes cannot be compared as if they used the same estimator
and length mix. Neither rule is validated as a historical mechanism.

Three invented-data checks passed. Exact rational event masses were
obtained independently by unconditioned prefix propagation and by
propagation conditional on completion length. The two calculations
matched all exported masses and scores. Producer .53 s, auditor .68 s.
Two sealed documentary kernel passes closed. See the
[protocol](../experiments/E1216_CAUSAL_SHELF_EDGE_CONTROL_PROTOCOL.md),
results and
closure.
