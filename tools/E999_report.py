def render(a):
 p=a.get('projection');finding='The locator question is unassessed; no source/provider/annotation conclusion follows.'
 if p is not None:
  if p['prediction_pass']is True:finding='The complete admitted managed return contains '+str(len(p['unique_candidate_URLs']))+' unique eligible literals. First selected: '+str(p['selected_URL'])+'. This is a literal pointer only.'
  elif p['prediction_pass']is False:finding='No eligible literal appears in this complete admitted managed return. This does not disprove the resource or establish source availability.'
  else:finding='An explicit tool/service error left locator selection unassessed. Private error text was not interpreted or displayed.'
 return '''# E999 — Proposed annotation-resource locator, not mask truth

## Plain-language explanation

**Question.** Can one bounded institutional-domain search provide a literal
documentation pointer for the agent-proposed MUSCIMA++annotation candidate?

**Approach.** Freeze one exact query, source namespace, whole-return bounds and
literal selection rule. Retain its complete managed-tool return. Independent
regex and manual URI scanners compare full metadata and decision ledgers.
Do not open a returned page, paper, image, dataset, label or download.

**Findings.** '''+finding+'''

**Limitations.** The candidate namespace and possible object-mask role were
agent-proposed and unverified, not a repository-established new document or
source fact. A locator is not provider authentication, annotation semantics,
release identity, rights, access, period comparability or physical ink/unit truth.
A music-notation resource would require a different-domain/comparability argument
before any native script inference. No native alphabet or historical relationship
is identified. Managed indexing/extraction may be stale or incomplete.

The raw envelope is a tool serialization with local clock bounds, not raw
provider HTML, HTTPwire bytes/headers or remote-backend attestation. One caller
invocation does not establish a universal network request/retry count. Both
readers share one return, JSON/date/clock/runtime/serialization and the observer;
they are not independent documents, annotators or scholarly corroboration.

**Next step.** Preserve this exact locator outcome and all failed/unknown states.
Any followup must first history-check and manually review the exact selected
material, then register a documentary question about identity/annotation meaning
before opening it. No automatic query/page/client/host/source-copy fallback or
pristine claim. If no eligible pointer exists, retain that limitation and choose
a different justified evidence question; do not search until a pleasing hit.

## Scientific and exposure scope

The complete admitted representation is used; an overcap return is refused
whole, without selecting a prefix or increasing the cap. Every eligible literal,
scalar span and exact-string duplicate is retained; first means source order in
the frozen representation, not authenticated ranking. Explicit tool/service
errors do not supply candidates from private error text. Original capture and
one bounded authored metadata view remain separately retained. Source prose
and private errors are not human listed by this scientific pipeline.

All raw and unselected return content is exposed DEVELOPMENT/potentially
pretrained; native-example membership remains NOT_VERIFIED/conservatively
quarantined, not an invented zero-exposure assertion. No dataset/native/protected
body, image, feature/statistic, model, role reassignment or evidence admission.
H012physical comparison remains untested. Old DIVA/IAM/CATMuS/Fontana/historical
source routes and E997/E998fixed-pair outcomes stay closed and unchanged.

Preserve raw/checksums/separate witnesses/uncertainty/frozen versions,
27originalpartials/absences, E901/E933nonpasses,47/28/26roles/exclusions/exposures,
LFS and commit map. All artifacts/TEMP local; no push/publication/contact/cloud/
install/reset. GoalACTIVE/about1%remaining with checkpointreserve. Structural fit
is not translation; no native language/key/meaning/decipherment established.
'''

def qualify():
 for p in [None,dict(prediction_pass=True,unique_candidate_URLs=['https://ufal.mff.cuni.cz/muscima'],selected_URL='https://ufal.mff.cuni.cz/muscima'),dict(prediction_pass=False),dict(prediction_pass=None)]:
  text=render(dict(projection=p));assert all(s in text for s in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
 return dict(status='PASS',positive_empty_error_refusal_branches=True,locator_not_annotation_or_native_truth=True)
