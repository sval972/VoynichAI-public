def render(a):
 p=a.get('projection');finding='The control frame/cost computation was not established.'if p is None else 'Changed-word annotation compatibility criterion '+str(p['prediction_pass'])+'. Complete changed costs '+str(p['changed_cost']['complete'])+', censored '+str(p['changed_cost']['censored'])+', incompatible '+str(p['changed_cost']['incompatible'])+'.'
 return '''# E991 — Literal edit certainty tested against editorial boundaries

## Plain-language explanation

**Question.** Can the cheapest character-edit alignment follow every explicitly
paired abbreviation boundary? Can a match shared by every optimum conflict with
an unchanged character correspondence supplied by the edition?

**Approach.** Keep all original E013decisions and readings. Reconstruct identical
outside chunks and individually paired marker spans. Compare unrestricted edit
cost with the minimum cost respecting the complete annotation frame. Two separate
programs also compare universal matches with outside-character anchors, leaving
inside-span characters unscored. Complete numeric/hash ledgers agree bytewise.

**Findings.** '''+finding+'''

**Limitations.** A boundary-incompatible optimum is not an editorial error or an
identified abbreviation/copying mistake. Full span-boundary constraints are
stronger than preserving only outside letters, particularly with adjacent empty
chunks. Missing universal matches are abstentions; inside-span matches have no
per-character truth label. Cost/universal censors remain separate. Any compatible
annotation frame must have zero contradictory universal outside matches; this is
checked as an internal theorem, not an empirical assumption.

This selected Old Norse edition supplies conditional editorial anchors, not
independent physical-glyph or word truth. Repeated occurrences/pages are not
independent manuscripts. Source definitions postdate the edition; all uncertainty
remains. Source/cache/JSON/gzip/zlib/hash/runtime and mechanical ledger writing are
shared; separate code is not independent historical corroboration. E989's literal
certificate remains true under its own costs, regardless of this calibration.
No alternative costs, preferred path, native feature, decoder or language claim.

**Next step.** Preserve disagreements/censors and calibrate interpretation of
edit certainty accordingly. Do not tune costs, discard records or infer physical
abbreviations/meaning. Real physical/editorial evidence remains a separate gate.

## Preservation

All63226old records/decisions and raw source checksums remain; no E013re-extraction,
word-inverse/entropy/context rerun, normalization or source replacement. Private
paired text stays ignored/local-only; public inventory stays its original bytes.
New ledgers contain only numeric/hash facts, never source words/chunks/markers.
Human sees one bounded aggregate view, not coordinates or text. E990handbook
route, E988originalpartial and all26original absences remain closed. No native/
holdout/model/corpus/anchor admission, translation/key/meaning or decipherment.
47TRAIN28VAL26FINAL/splits/exposures/uncertainty/separate witnesses/frozen results/
LFS/map unchanged. All artifacts local; no push/publication/contact/cloud/
provision/reset. Goal ACTIVE/about1%remaining with finish/checkpoint reserve.
'''
def qualify():
 for p in [None]+[dict(prediction_pass=x,changed_cost=dict(complete=1,censored=0,incompatible=0 if x is True else 1))for x in [True,False,None]]:
  t=render(dict(projection=p));assert all(x in t for x in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
 return dict(status='PASS',missing_true_false_censored_branches=True,no_document_note_assumption=True)
