def render(a):
 p=a.get('projection');rows=[]if p is None else p['sources']
 findings='The pair source/identity contract is unassessed.'if p is None else 'Registered strict-UTF8/no-NUL pair criterion: '+str(p['prediction_pass'])+'.'
 for r in rows:
  findings+='\n\n'+r['role']+': '+r['source_status']+'; '+r['content_contract']+'.'
  if r['identity']is not None:findings+=' Metadata: '+str(r['identity'])+'.'
 return '''# E987 — Exact historical-candidate identity and format intake

## Plain-language explanation

**Question.** Can two exact files identified by E986be obtained and verified,
and are their unchanged bytes readable as UTF8without NUL?

**Approach.** Attempt each named Git object once. Preserve original responses
privately. Two separate programs check object identity, encoding and line-ending
counts; neither prints the text or changes it.

**Findings.** '''+findings+'''

**Limitations.** These are candidates named original, not authenticated raw
manuscript transcriptions or confirmed inputs to the code. Encoded LF segments
are not physical lines, record IDs or independent witnesses. Obtained files
remain DEVELOPMENT/potentially pretrained, same upstream provenance. An
unavailable or malformed source is unassessed, never a negative language result.
No source text, native holdout, alignment, entropy or decipherment is evaluated.
The reported old commit link, author/date, parent variable, actual execution,
editorial correspondence and physical abbreviation truth remain unverified.

**Next step.** Use only an established result to formulate a separately frozen
provenance/format question. No retry, alternate source, reduced pair, role repair,
extra E985code or E018–E020gate relaxation follows from this intake.

## Preservation

Original source/header/error/packet bytes stay ignored and local-only, with
separate hash bindings, never release tracked or promised clone-available.
Whole candidate contents conservatively quarantined; native-example membership
NOT_VERIFIED, not inferred from paths. Both implementations use the same source,
JSON/hash/runtime/formal Git conventions; independent code is not independent
historical evidence. Client metadata is not a wire trace. No language, cipher,
key, sound or meaning is established. Structural fit is not translation.
All25original partials/conditional absences and failed gates remain unchanged;
47TRAIN/28VAL/26FINALholdouts and split/exposure restrictions stay closed.
All artifacts local; no push/publication/contact/cloud/provision/reset.
Goal ACTIVE towardabout1%remaining with completion/checkpoint reserve.
'''
def qualify():
 for p in [None,dict(prediction_pass=None,sources=[]),dict(prediction_pass=False,sources=[]),dict(prediction_pass=True,sources=[])]:
  t=render(dict(projection=p));assert all(x in t for x in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
 return dict(status='PASS',missing_true_false_unassessed_branches=True,no_documentary_note_requirement=True)
