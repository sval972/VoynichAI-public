# E642: old completed searches now have independently verified certificates

## Plain-language explanation

**Question.** Can we verify the remaining completed rejections without asking
the search to explore more possibilities?

**Approach.** Replay only searches that had already finished. Give them time
to write proof records, but cap their search steps and stored states at the
exact saved counts. Check that every completed branch matches, then verify
the records with a separate program.

**Findings.** All 3,673 artificial replays and all 20 manuscript replays match
their saved walks exactly, and every certificate verifies. This confirms four
previously unresolved 18-group rejections. Their unchanged 42-group extensions
also inherit rejection of the same restricted rule family.

| Observation groups | One-expanded-letter cases confirmed impossible | Unknown |
|---:|---:|---:|
| 18 | 12 of 16 | 4 |
| 42 | 12 of 16 | 4 |

**Significance.** In those rejected cases, a fitting rule from the broader
one-or-two-symbol model would need at least two underlying letters to expand.
The old unknowns that lacked any completed search remain unresolved. This
gives a reliable conditional complexity limit and preserves the distinction
between a computation that failed to finish and a model that cannot fit.

**Limits.** This is not a language rejection or an actual property established
for the manuscript's letters. Our dictionaries are incomplete, formal units
are not verified physical glyphs, and the source/sample cases are correlated.
The broader model outcomes are unchanged. No intended word, sound, unique key
or translation has been found.

**Next.** Address broader calibration with known controls where several letters
expand. Test whether being told only letter lengths makes recovery easier;
that would diagnose missing information, not supply a real manuscript clue.
A later internal paper edition can synthesize these verified limits and gaps.

## Exact resource policy and verification

E639's complete K1negative cases mechanically define all 20 targets; no language
or favorable-result selection. Cases it left unknown are excluded from this
certification-only study. Source, finite vocabulary, direction, full alphabet,
observation groups, K1 and L2 remain unchanged. No old key or proposed word is
passed as a seed.

Each replay uses max_nodes=max(1,old.nodes),max_states=max(1,old.states),60s.
The floor permits zero-work empty-factor cases, whose completed outputs must
still use exactly zero nodes/states. Original searches had a15s time allowance;
the larger wall-clock allowance records the same bounded walks. It is not a
fair runtime benchmark. Total and every branch's statuses, counters, domains,
ordinary witness and negative labels match. Six new counter-policy adversarial
fixtures plus E641's54 make60 fixtures. Source-free qualification passes before
native replay and every phase's code/inputs/outcomes remain hash-bound.

Separate literal sparse/DAG verification accepts all20native certificates with
zero verification censors. It imports neither adapter, decision engine nor
replay harness. Counter equality alone is not accepted as a negative proof.
Native producer body 162.132119seconds; proof audit
122.988047seconds, descriptive only. All six guards close cleanly.

Consolidation and its separate audit reconstruct old child evidence, apply
verified new certificates, check exact18prefixes, and retain all parent fields.
The32union cases and512sample-specific member records agree. At each sample,
the K1child excludes192of256old route members and leaves64unknown; K0excludes
all256. No child-negative-to-parent-negative implication is made.

Broad parent ordinary {'18': {'POSSIBLE': 8, 'UNKNOWN_CENSORED': 8}, '42': {'UNKNOWN_CENSORED': 16}}; formal
{'18': {'UNKNOWN_CENSORED': 16}, '42': {'UNKNOWN_CENSORED': 16}}. Parent certificates and counts remain referenced to
the unchanged E641evidence. The parent family's existence is not asserted where
unknown; the two-expanded-letter lower bound is conditional there. Existing
18group ordinary fits are nonunique structural possibilities, not meanings.

No new native/protected/image exposure, source normalization/witness merge,
vocabulary/code-bound expansion, GPU/Azure, publication/contact or reset.
All old censors, failed readiness gates and source uncertainty remain intact.

Sources: [protocol](../experiments/E642_COMPLETED_SEARCH_CERTIFICATE_REPLAY_PROTOCOL.md),
native certificate audit,
consolidated matrix,
independent consolidation audit,
conditional lower bounds.
