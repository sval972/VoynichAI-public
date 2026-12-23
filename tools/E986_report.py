def render(a):
 p=a.get('projection')
 if p is None:findings='The metadata contract was not established; no candidate inventory is admitted.'
 else:findings='The exact code-input candidate-presence criterion is '+str(p['prediction_pass'])+'. Exact per-name counts are '+str(p['inventory']['query_counts'])+'. Every matching path and shared object-ID group is retained in the machine result.'
 return f'''# E986 — Candidate input objects in a retained Git tree

## Plain-language explanation

**Question.** Does the already pinned repository inventory contain candidate
files for the exact names seen in the preparation code?

**Approach.** Check the cached metadata hash and reconstruct its Git tree with
two separate programs. Validate three known object anchors. List exact basename
matches and shared object IDs, preserving all ambiguity and dependent copies.

**Findings.** {findings}

**Limitations.** A matching filename does not establish the code's unseen parent
path or actual input role. A shared object ID is not a new independent witness
or a new payload verification. Blob sizes are API statements, not authenticated
by the Git tree itself. The old commit link remains reported, without fresh
commit-object, authorship, date or execution authentication. No blob, commit
body, original manuscript, physical abbreviation or semantic link is read here.

**Next step.** Preserve exact candidate identities and unresolved roles. Any
future payload/provenance question needs its own history review and protocol;
no alias repair, automatic retrieval, control admission or tied-path preference.

## Scope and preservation

This is reused DEVELOPMENT metadata, already parsed in E004a, not a first-use or
pristine-source claim. The full raw tree remains ignored/local-only and hash-bound;
no clone-availability promise or raw source redistribution. Source code outside
E985's window and the cached commit response are not read or parsed. Git tree
identity does not establish a manuscript language, cipher, key or meaning.
No native/holdout body, feature, statistic, model, linked file or new source
request. All25originalpartials/conditional absences, frozen negatives, source
checksums/separate witnesses, split/exposure logs, closed holdouts, LFS/map and
E981coverageFalse/E982opaque-only/E983partial/E984ties/E985limits remain.
All artifacts local. No push/publication/contact/cloud/provision/reset.
Goal ACTIVE towardabout1%remaining with completion reserve. No decipherment.
'''
def qualify():
 for a in [dict(projection=None),dict(projection=dict(prediction_pass=False,inventory=dict(query_counts=[]))),dict(projection=dict(prediction_pass=True,inventory=dict(query_counts=[])))]:
  text=render(a);assert all(v in text for v in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
 return dict(status='PASS',missing_and_computed_true_false_report_branches=True)
