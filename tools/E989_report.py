def render(a):
 p=a.get('projection');r={}if p is None else p['certificate'];finding='The literal certificate was not established.'if p is None else 'Certificate status '+r['status']+'; majority criterion '+str(p['prediction_pass'])+'.'
 if r.get('status')=='COMPLETE':finding+=' Every optimum shares '+str(r['universal_match_count'])+'exact matching position pairs, out of '+str(r['shorter_scalar_count'])+'positions in the shorter unchanged file. Minimum distance '+str(r['distance'])+'; path count capped at2is '+str(r['optimal_path_count_cap2'])+'.'
 return '''# E989 — Exact matches that every optimal literal alignment shares

## Plain-language explanation

**Question.** When two cleaned historical files have several equally cheap
character alignments, does a majority of the shorter file still have a fixed
exact counterpart in every optimum?

**Approach.** Keep the original characters and edit costs. Two separate programs
compute every edge that can occur in an optimum, then find edges shared by all
optimal paths. Compare the complete match-coordinate bytes without displaying
them or choosing a representative path. Exhaustive invented examples use an
explicit path-intersection oracle independent of the mathematical cut method.

**Findings.** '''+finding+'''

**Limitations.** Shared matches are only consequences of this fixed literal
score and these cleaned files. They are not verified physical glyphs, source
records, editorial intentions, abbreviation expansions or meanings. One-half
is a literal majority threshold, not a calibrated historical-support gate.
The minimum-cost path count2means at least2, not exactly2. Sources and formal
mathematics/JSON/hash/runtime/OS are shared; independent code is not independent
historical evidence. Source/cell-cap/deadline failures are unassessed, never zero
shared matches. No chosen tie, character repair, corpus, model or native test.

**Next step.** Preserve the complete uncertainty certificate and source limits.
Physical/editorial correspondence remains necessary before any expansion or
translation claim. No cost/band/threshold/character-exclusion search or source
route retry follows from this finite experiment.

## Preservation

E984original uniquenessFalse/result/costs remain unchanged. E988original freeze partial/absent outputs remain unchanged; this is the separately registered first source computation. E985outside-window
code and E987unavailable original candidates remain closed; E018–E020failed
gates stay failed. Raw sources and full numerical matrices/coordinates stay
ignored/local-only with separate hashes, never source copies/release tracked or
promised clone-available. Human sees one bounded aggregate metadata view only.
No language, cipher, key, sound, meaning or decipherment established. Structural
fit is not translation. All26originalpartials/conditional absences, E901/E933
technical nonpasses, frozen source versions/checksums/separate witnesses,
uncertainty/splits/exposures/47TRAIN28VAL26FINALclosed holdouts/LFS/map preserved.
All artifacts local; no push/publication/contact/cloud/provision/reset. Goal
ACTIVE/about1%remaining with completion/checkpoint reserve.
'''
def qualify():
 for p in [None,dict(certificate=dict(status='CENSORED_CELL_CAP'),prediction_pass=None),dict(certificate=dict(status='COMPLETE',universal_match_count=0,shorter_scalar_count=4,distance=1,optimal_path_count_cap2=2),prediction_pass=False),dict(certificate=dict(status='COMPLETE',universal_match_count=3,shorter_scalar_count=4,distance=1,optimal_path_count_cap2=1),prediction_pass=True)]:
  text=render(dict(projection=p));assert all(x in text for x in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
 return dict(status='PASS',missing_censored_true_false_branches=True,no_document_assumption=True)
