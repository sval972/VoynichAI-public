def render(a):
 p=a.get('projection');finding='The cached XML/reference contract was not established.'if p is None else 'The single source-description basic-address criterion is '+str(p['prediction_pass'])+'. Ref count '+str(p['TEI_ref_count'])+'; target-attribute count '+str(p['TEI_ref_target_count'])+'.'
 return '''# E990 — A literal reference in the historical control's cached XML

## Plain-language explanation

**Question.** Does the source description contain a single ordinary HTTP-address
candidate that could guide a separately registered documentary/physical review?

**Approach.** Check the existing XML, local definitions and old schema hashes.
Two readers reconstruct complete element/attribute counts and extract only the
one reference target and its ancestry. No target, catalogue or image is fetched.

**Findings.** '''+finding+'''

**Limitations.** An address inside sourceDesc is not authenticated host ownership,
reachability, an image, manuscript-page binding, glyph or correct expansion.
The address grammar is deliberately limited, not full RFC validation. Facsimile
textual readings are not photographs. Both readers share source definitions,
mechanical prologue validation, Expat/runtime/hash/JSON; independent code is not
independent documentary evidence. A's existing parser buffers source text and
B decodes the complete existing XML; neither extracts/displays ref or word text.
The2025definitions postdate the2016edition; source/entity-version uncertainty
and E012physical/readiness limits remain. This is reused DEVELOPMENT/potentially
pretrained material, not pristine corroboration. No native or holdout input.

**Next step.** Preserve the exact literal candidate and context if established.
Any target intake needs its own source-history review, frozen protocol and
independent checks. A failed candidate does not justify URI repair, extra XML
fields, source versions, catalogue/host/client/copy substitutes or image claims.

## Preservation

Raw XML/definitions remain ignored/local-only, separately hash-bound, never
release promoted or promised clone-available. Human sees only the original
bounded reference-metadata view; no source-body quotation or target follow.
E273already quantified complete-word ambiguity; that abandoned preparation is
not a new experiment or repeated finding. E265/E274negatives, E989finite
certificate, E988original partial and all26original absences remain unchanged.
47TRAIN28VAL26FINALclosed holdouts, uncertainty/splits/exposures/checksums/separate
witnesses/frozen results/LFS/map preserved. No language/key/meaning/decipherment;
structural fit is not translation. All artifacts local; no push/publication/
contact/cloud/provision/reset. Goal ACTIVE/about1%remaining with finish reserve.
'''
def qualify():
 for p in [None,dict(prediction_pass=False,TEI_ref_count=0,TEI_ref_target_count=0),dict(prediction_pass=True,TEI_ref_count=1,TEI_ref_target_count=1)]:
  t=render(dict(projection=p));assert all(x in t for x in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
 return dict(status='PASS',missing_computed_true_false_branches=True,no_source_body_document_note_required=True)
