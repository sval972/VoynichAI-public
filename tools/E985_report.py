def render(a,decision,notes=None):
 p=a.get('projection');support=decision['manual_support']
 if p is None:findings='The source/window contract was not established. No documentary interpretation is supported.'
 elif p['prediction_pass']is False:findings='The frozen literal locator did not admit a source window. Documentary support remains unassessed.'
 else:findings='Both programs agree on the fixed code window. Manual source-support flags are '+str(support)+'. These flags describe this window, not execution or historical truth.'
 text=f'''# E985 — Local historical-export preparation-code window

## Plain-language explanation

**Question.** Does the cached preparation script document a source-record link
or editorial transformation that literal text alignment cannot identify?

**Approach.** Verify the existing source bytes, locate a fixed window using three
preregistered literal variants, and compare independent frame/window programs.
Read that one window privately and check any notes against exact source spans.
The original script is not executed and none of its data paths is followed.

**Findings.** {findings}

**Limitations.** This is reused DEVELOPMENT code from the same research source,
not independent confirmation. A statement in code is not evidence that it ran
on the retained exports. Two literal-note validators check span mechanics, not
the observer's interpretation, original handwriting, abbreviation or meaning.
Unknown remains unknown; a negative flag is limited to the admitted window.
Omitted source prefix/suffix are closed to human reading in this scope.

**Next step.** Preserve any concrete documentary pointers and unresolved links.
Require source-controlled record/editorial correspondence before learning
expansion rules; no changed edit costs or preferred tied E984alignment. Any new
source/data question needs its own history review and frozen protocol.

## Source and preservation limits

The17498byte pinned Rmd source and actual raw windows/tool return stay in the
ignored local research cache; tracked records contain hashes/offsets and bounded
attributed notes. No raw source/view is release-staged or clone-available by
promise. Redistribution rights remain unverified. Independent programs share
source, UTF8/hash/runtime/OS and one observer; not independent source witnesses.
All code/example content remains conservatively quarantined from native feature,
anchor, role or confirmation use. No linked file, new network source, native
data/holdout, model, physical glyph or semantic admission. All25originalpartials,
E981coverageFalse/E982opaque-only/E983partial/E984ties, raw/checksums/witnesses,
uncertainty, frozen results, split/exposure logs, closed holdouts, LFS/map preserved.
No language/key/cipherfamily/meaning or decipherment established. All artifacts
local, no push/publication/contact/cloud/provision/reset. Goal ACTIVE/about1%.
'''
 if notes is not None:
  text+='\n## Attributed observations, inferences and unknowns\n\n'
  for label,key in [('Observations','observations'),('Inferences','inferences'),('Unknowns','unknowns')]:
   text+=label+':\n\n'+''.join('- '+v+'\n'for v in notes[key])+'\n'
 return text
def qualify():
 for a,d in [(dict(projection=None),dict(manual_support=None)),(dict(projection=dict(prediction_pass=False)),dict(manual_support=None)),(dict(projection=dict(prediction_pass=True)),dict(manual_support=dict(owned=False)))]:
  text=render(a,d);assert all(v in text for v in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
 return dict(status='PASS',absent_no_locator_and_present_windows_supported=True)
