"""Frozen numerical report path supports computed, censored and absent results."""
def report(a):
 p=a.get('projection');pred=a.get('prediction_pass')
 if p is None:findings='The required numerical result is unavailable. No uniqueness or distance claim is supported.'
 elif p['edit_distance']is None:findings='The fixed computation bound censored the comparison. Distance and uniqueness remain unassessed.'
 else:
  status='one'if p['optimal_path_count_cap2']==1 else'at least two'
  paths='There is one optimal transition path.'if status=='one'else'There are at least two optimal transition paths.'
  findings=f"The exact unit-cost edit distance is {p['edit_distance']}. {paths} The registered unique-alignment prediction is {pred}."
 return f'''# E984 — Fixed literal alignment of two historical exports

## Plain-language explanation

**Question.** Do these two already cached representations have a unique best
character alignment under a fixed edit model?

**Approach.** Preserve every original decoded character and line ending. Compare
independent exact row/anti-diagonal computations with fixed insertion, deletion
and substitution costs. Keep a path count capped at two.

**Findings.** {findings}

**Limitations.** An edit path relates Unicode positions, not original ink or
known abbreviation expansions. Multiple optimal paths prevent choosing a unique
correspondence from this score alone. A unique path would still not establish
physical, linguistic or historical truth. Two exports of one work are correlated
representations. They are reused DEVELOPMENT data and retain chronology,
cleaning, boundary and rights limits. No native text or holdout was used.

**Next step.** Preserve ambiguity and use documentary/physical alignment evidence
before learning expansion rules. Do not choose a preferred tied path, change
costs, widen a failed computation bound or treat this as a manuscript reading.

## Exact interpretation and preservation

Primary prediction tests uniqueness under the registered literal model only.
The saturated count2 means at least two, never exactly two or two meanings.
The count aggregates optimal paths with saturation; individual paths are not
recovered or retained. No preferred alignment or raw historical text appears
in these summaries. Original scalar/line-ending
policies remain unchanged; no casefold/normalization/spacing or prefix trimming.
The heuristic witness in B supplies an upper bound only, never its distance
answer. Shared recurrence/UTF8/hash/OS/runtime remain limitations; independent
programs are not independent documentary witnesses or outside scholarly review.

Raw inputs remain in the ignored local E004a cache, pinned by source spec and
local-input bindings. They are not forced into Git or copied into tracked outputs;
clone availability/redistribution rights are not claimed. Reproduction requires
those existing cached sources. Source code or new external resources are not run.

No manuscript language/key/cipherfamily/meaning, physical abbreviation, causal
comparison or decipherment is established. Preserve all25originalpartials,
E981coverageFalse/E982opaque-only result/E983partial, closed native holdouts,
split/exposure logs, LFS/map, prior protocols/results/checksums and witnesses.
All artifacts local, no push/publication/contact/provision/reset. Goal ACTIVE
toward about1%remaining, reserving completion/checkpoint/local commit.
'''
def qualify():
 for a,phrase in [(dict(projection=None,prediction_pass=None),'unavailable'),(dict(projection=dict(edit_distance=None),prediction_pass=None),'censored'),(dict(projection=dict(edit_distance=1,optimal_path_count_cap2=1),prediction_pass=True),'one optimal'),(dict(projection=dict(edit_distance=1,optimal_path_count_cap2=2),prediction_pass=False),'at least two')]:
  text=report(a);assert phrase in text and all(v in text for v in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
 return dict(status='PASS',computed_true_false_censored_and_absent_report_paths=True)
