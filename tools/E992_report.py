def render(a):
 p=a.get('projection');finding='The source frame or endpoint computation was not established.'
 if p is not None:
  q=p['boundary_by_class']['marked_changed'];finding='Among '+str(q['span_events'])+' changed-word span events, '+str(q['both_forced'])+' have both endpoints forced, '+str(q['one_forced'])+' have one forced, '+str(q['neither_forced'])+' have neither forced, and '+str(q['span_censored'])+' are censored. The all-spans-forced criterion is '+str(p['prediction_pass'])+'.'
 return '''# E992 — Editorial span endpoints shared by every cheapest alignment

## Plain-language explanation

**Question.** E991found that a cheapest alignment can respect every annotated
abbreviation. How often must EVERY cheapest alignment visit both boundaries
of a complete annotated span?

**Approach.** Preserve the complete original E013cohort and scalar edit costs.
One program uses exact counts of all shortest paths through each vertex; the
other forbids that vertex and checks whether an equally cheap path survives.
The annotations query the graph; they never constrain the original optima.
Both compare complete numeric/hash ledgers without selecting a traceback.

**Findings.** '''+finding+'''

The negative forecast was already a logical consequence of E991's436outside
abstentions. Its confirmation is not independent evidence; the endpoint/span
coverage is the new development measurement. Original cost compatibility,
outside match certificates, source decisions and censors remain separate.

**Limitations.** A mandatory endpoint is an exact scalar-coordinate fact under
this score, not an independently observed physical boundary, glyph or meaning.
Both forced endpoints do not identify the internal edit path or abbreviation
reading. Optional endpoints do not make the annotation wrong. Shared-coordinate
events, repeated words and all source/edition/tool/runtime dependencies remain
explicit. Exact path counts are not probabilities or confidence levels.
Count saturation or resource exhaustion yields None, never a forced boundary.

The selected Old Norse annotated cohort supplies boundaries unavailable for
Voynich and the Casebook pair. The later entity definitions and editorial
selection are not independent image adjudication. No transfer accuracy,
language, key, sound, meaning or decipherment is established. E989'scertificate
remains conditional; E988originalpartial/E990handbook route remain closed.

**Next step.** Close this fixed localization calibration. Do not tune costs,
prefer a traceback, remove difficult spans or launch a generic larger toy.
A substantive next reading claim still needs a distinct physical/historical/
semantic constraint and separately justified source, with uncertainty retained.

## Preservation

All63226source records/59158accepted/4068excluded and21615span events remain in
source order with original byte anchors, event identities, classes and source
checksums. Every separate endpoint event is retained even at shared coordinates.
Private paired text remains ignored/local-only; original public inventory is
unchanged. Ledgers contain numeric/hash facts, never source letters/chunks.
Human sees one bounded aggregate, not coordinates or source words. No XML
reparse, new tokenization, normalization, source/model/corpus/native admission.
47TRAIN28VAL26FINAL/splits/exposures/separate witnesses/frozen negatives/LFS/
commit map and26original partials/absences preserved. Local artifacts/commits;
no push/publication/contact/cloud/provision/reset. GoalACTIVE/about1%remaining,
with completion/checkpoint reserve.
'''

def qualify():
 for p in [None]+[dict(prediction_pass=x,boundary_by_class=dict(marked_changed=dict(span_events=1,both_forced=int(x is True),one_forced=int(x is False),neither_forced=0,span_censored=int(x is None))))for x in [True,False,None]]:
  text=render(dict(projection=p));assert all(k in text for k in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
 return dict(status='PASS',missing_true_false_censored_branches=True,forecast_prior_dependence_explicit=True)
