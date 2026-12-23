# E028 design brief: trace the explicit previous-ending prefix mechanism

## Plain-language explanation

The tested generator includes a rule about the previous word but still misses the manuscript's overall neighboring-word pattern. Before changing that rule, measure how often it actually activates and whether its proposed prefix survives into the final text. This can distinguish a weakly used rule from one whose effects are removed by later steps.

Freeze a bounded instrumentation protocol before new runs or source changes. Retain E026 primary source/configuration/seeds 19/55 and runtime; no new settings search. Add observation-only counters/trace events with no added random draws, string/map mutations or iteration reordering. Record entry conditions at choosePrefix (trial j, previous dy-ending and existing rand), proposed q branch, and downstream acceptance/trim/combined/reuse effects only if they can be linked unambiguously. Do not call a proposal a realized next-word event. Require instrumented full text to exactly equal the saved E026 outputs for both seeds before interpreting counts.

Separate code-level event tracing from observational output statistics. If the full event-to-final-word link is ambiguous, report that limit and use clearly defined counts rather than guessing attribution. Bound trace storage and process time before execution. Do not acquire embedded manuscript dictionaries or use reserved folios. A future ablation should be a separate fixed variant with preserved random-draw semantics; paired seeds alone do not imply matched trajectories after branching.

Prior E027 mismatch constrains two fixed outputs, not all copy mechanisms. Broad claims overlap possible prior work; any paper contribution needs the existing prior-art/provenance/confirmation gates. Continue to preserve fixed models and historical controls rather than tuning a visually convincing imitation.
