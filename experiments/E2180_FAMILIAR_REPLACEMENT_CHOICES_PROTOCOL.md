# E2180. Do contextual signs beat word frequency among familiar replacements?

## Fixed question and source

The context models in E2178 forecast the sign better than
role/width/position frequencies. They may benefit from putting
more weight on familiar spellings. Give all arms the same list
of familiar legal replacements at the observed site and compare
the rest of the word against a frequency reference for the
complete candidate words. This is a stronger within-list
comparison at the same documented change.

Use exact strict E008 derived TRAIN archive once per phase,
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
[History and candidate rationale](20261118_E2180_CANDIDATE_DECISION.md).
Keep original E1711 roles, both separate transcripts, literal
pages, original physical groups, counts, token spellings and
original same-role page tapes. Use E2178's identical legal-site
geometry and off-fold Q fitting, with three fit folds, next
reserved fold and one held physical group fold. Previous
scopes remain closed. No new word boundaries or protected,
raw, images, outside, historical or reused material.

## Conditional models and decomposition

Use all original three-slot windows. A variant event is a
different word at the same shape (width, initial q and final y),
with one differently shaped intervening word and exactly one
changed typed sign. Supply the actual anchor and changed site.
Retain every exact or other outcome in the eligibility census.
Give all laws the same fitting-known full words among all legal
different substitutions. The fitting lexicon and same-role
complete word counts use only the off-fold fitting rows.

- POSITION uses the E2178 fitted role/width/position sign counts
  and adds one-half per candidate.
- LEXICAL uses counts of the full candidate word in the original
  role and adds one-half to each. This gives explicit weight to
  frequent known words while ignoring other spelling structure.
- TYPED and GROUPED use the same E2090 E2178 matched width and
  familiarity word scores, restricted to the identical known set.

Each law normalizes within the set. A known target with one
candidate supplies no decision between choices, so preserve it
in KNOWN_ALL only. For known outcomes also record complete legal
position and context scores as in E2178. Each full log-score
difference equals the log difference in total probability of the
known subset plus the log difference conditional on that subset.
Keep the signed components and their sums over the same physical
groups. This is an exact decomposition, including when all
candidate mass is known. The unseen case has a full score and
diagnostic mass only. It receives no familiar-list score.

## Support, inference and execution

Primary KNOWN_MULTIPLE means actual known target and two or more
fitting-known legal candidates. Require 30 outcomes in 15 physical
groups in each original witness. This stricter geometry was checked
using E2178's already emitted eligible TRAIN support, 35/17 and
114/27. These exact counts must reproduce in the fresh computation.
The KNOWN_ALL and WITHIN_LINE companions require 50/16 and 18/9.
WITHIN_LINE restricts the multiple-candidate cohort to one line.
All complete windows and all outcomes stay recorded. Compare
conditional word log probabilities with equal physical group
weights, 2,000 frozen resamples, every single-group deletion and
.02 bit practical margin. Require each context law to beat
LEXICAL in both recordings to declare its gain. Record typed
versus grouped and context/LEXICAL versus POSITION companion
contrasts. Preserve insufficient support, open and equivalent
outcomes. Compare full event roster and log-score means against
E2178's frozen closure for the unchanged complete comparison.

Use local CPU with a checkpoint per physical group, 240 seconds
cooperative and 768 MiB per phase, 8 MiB encoded result and
32 MiB persistent package. Expect under two minutes of analysis.
Qualify direct finite known membership algebra, both complete
invented phases, independent output inference and 84 regressions.
Preserve any original failures and retire unused exact passes.
The outcome constrains a familiar-only structural comparison
without an established writing process or reading.

Check the stored predictions and group inference with
`python -B -m results.E2180.preparation.verify_outputs`.
Use `--owned RUN_ID` for a saved invented rehearsal.
