from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/LR079_preregistration.json');verify_bindings(p['bindings']);out=Path('results/LR079/v1');report=Path('reports/LR079_BOTANICAL_CONTROL_METADATA_REPORT.md');stage=sys.argv[1]
if stage=='prepare':
    calls=[load(x) for x in sorted(out.glob('web_call_*.json'))];assert len(calls)==5
    counts={k:sum(len(c['args'].get(k,[])) for c in calls) for k in ['search_query','open','click','find']};assert counts==dict(search_query=2,open=2,click=3,find=0)
    dump(out/'operation_ledger.json',dict(queries=2,substantive_opens=5,finds=0,web_calls=5,unused_open_budget_closed=1,downloads=0,image_views=0,texts_admitted=0,failed_archive_wrapped_links=2,catalog_timeout=1,both_source_lanes='NOT_READY_FOR_KNOWN_BOTANICAL_IMAGE_TEXT_CONTROL',underlying_canonical_link='Explicit original institutional URL printed in returned archive page; different endpoint/version, not retry of failed archive URL',representations_not_raw_HTTP_or_complete_sources=True))
    assert not report.exists();report.write_text('''# LR079: botanical control metadata remains insufficient for a reading task

## Plain-language explanation

**Question.** Can an institutional source provide a clearly documented botanical
drawing and label for testing image-to-name reasoning on known material?

**Approach.** Make two fixed institutional searches and follow supplied links,
keeping the old low-resolution control and native optical limits unchanged.

**Findings.** Austrian National Library pages document the Vienna Dioscorides
and multilingual plant-name annotations, but the reached catalogue link times
out. We do not establish a particular plant folio, image route, label reading
or usable resolution. The second query supplies no usable BnF item in the
retained combined results. Neither source lane is ready for the proposed task.

**Significance.** A famous illustrated herbal is not automatically a usable
known-answer control. We retain this lead without inventing an image endpoint,
choosing a plant to match Voynich or equating later annotations with original
language. The missing source link does not refute botanical approaches.

**Limitations.** Search results and catalog metadata cannot certify pixels,
historical name spellings or exclusive species identities. The failed route
does not prove an object is unavailable. No image or full text was acquired.

**Next step.** Close this bounded metadata check. A future source-derived
catalogue/folio acquisition could revisit the explicit item identifier under
a separate protocol. In the meantime, investigate authentic deciphered-cipher
controls to test broader boundary/null/homophone mechanisms with known answers,
rather than force a botanical clue or tune the closed structural matrix.

## Attributed source observations

The institutional conservation article identifies Cod. med. gr.1 as an early
sixth-century Constantinople manuscript, with texts by more than one author.
It documents multilingual additions/translations of plant names and repeated
rebinding/restoration. Its note explicitly withholds an exact creation year.
These are attributed collection statements, not our reading of original ink.
[Institutional archived article](https://webarchiv.onb.ac.at/web/20260618005843/https:/www.onb.ac.at/mehr/blogs/detail/ein-weltkulturerbe-und-seine-einbaende-der-wiener-dioskurides).

The current library heritage page describes an illustrated medicinal-plant
book and supplies a catalogue link resolving to AL00231630. That item request
times out, so language, folio/plant mapping, delivery resolution, item rights
and usable label correspondence remain unqualified by this check.
[Institutional heritage page](https://www.onb.ac.at/mehr/ueber-uns/unesco-weltdokumentenerbe).

## Preservation and bounds

Two fixed queries, five substantive opens/clicks, zero finds, zero ordinary
downloads/images/views/corpus admissions. The unused sixth open is closed.
Two archive-wrapped outgoing URLs fail with cache misses; the original
institutional heritage URL printed in the archive is then opened successfully.
This is an explicit source-derived canonical endpoint/version, not a guessed
asset, mirror or repeated retry of the failed archive URLs. The subsequent
catalogue timeout is preserved without another attempt.

All five complete returned web representations and arguments are retained
and hashed. They contain selected lines/search extracts, not original HTTP
bodies or full source copies. Artifact audit checks bounds, provenance and
nonadmission, not independent historical scholarship or botanical adjudication.
No new protected/native text, image, feature, dictionary, GPU/Azure resource,
researcher contact, publication or reset. Prior E380–382 and optical gates stay.

[Scope](../literature/notes/LR079_labeled_botanical_control_scope.md),
[operation ledger](../results/LR079/v1/operation_ledger.json).
''',encoding='utf8')
    paths=[x.as_posix() for x in out.glob('*.json')]+[report.as_posix(),'tools/LR079_metadata_checkpoint.py'];f=Path('data/metadata/LR079_output_freeze.json');assert not f.exists();dump(f,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_artifact_audit=True))
elif stage=='audit':
    verify_bindings(load('data/metadata/LR079_output_freeze.json')['bindings']);calls=[load(x) for x in sorted(out.glob('web_call_*.json'))];joined='\n'.join(c['result'] for c in calls);assert all(isinstance(c['result'],str) and c['result'] for c in calls)
    for phrase in ['Cod. Med. gr. 1','AL00231630','Timeout fetching','Cache miss','Pflanzennamen']:assert phrase in joined,phrase
    assert len(calls)==5 and sum(len(c['args'].get('search_query',[])) for c in calls)==2 and sum(len(c['args'].get('open',[]))+len(c['args'].get('click',[])) for c in calls)==5
    assert load(out/'operation_ledger.json')['downloads']==load(out/'operation_ledger.json')['image_views']==0
    for phrase in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**']:assert phrase in report.read_text(encoding='utf8')
    dump(out/'independent_artifact_audit.json',dict(all_complete=True,web_returns=5,queries=2,opens=5,finds=0,admitted_sources=0,scope='Retained tool-return/budget/provenance replay, not independent historical or physical validation'))
elif stage=='seal':
    b=dict(p['bindings']);b.update(load('data/metadata/LR079_output_freeze.json')['bindings']);verify_bindings(b);assert load(out/'independent_artifact_audit.json')['all_complete']
    dump(Path('results/LR079/retention_validation.json'),dict(all_complete=True,queries=2,opens=5,finds=0,known_botanical_control_ready=False,new_images=0,new_semantic_anchor=False,unused_budget_closed=True))
    print(seal('LR079',report.as_posix(),'LR079institutional botanical lead retained but no qualified folio/image/label;2queries/5opens, archive errors/catalog timeout preserved, no images or semantic anchor. Bounded route closed.',['literature/notes/LR079_labeled_botanical_control_scope.md'],'Primary institutional botanical control metadata only, with access failures and no item/image admission',b))
else:raise ValueError(stage)
