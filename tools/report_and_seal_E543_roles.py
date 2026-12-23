from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E543_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E543_observation_freeze_v1.json')['bindings']};verify_bindings(bindings);a=load('results/E543/v1/independent_geometry_role_audit.json');g=load('results/E543/v1/grades.json');assert a['status']=='pass_computational_not_visual_replication' and len(g['ordinary_note_contexts'])==5 and not g['eligible_mainlike_caption_contexts']
for tag in ['E543_FIXED_TRAIN_CENTRAL_ROLE_CONTEXTS','E543_INDEPENDENT_CONTEXT_GEOMETRY_ROLE_AUDIT']:check_guard(tag)
report='reports/E543_CENTRAL_WRITING_ROLE_READINESS_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E543 — Five central notes do not supply a certified native month-name crib

All five fixed central contexts contain a prominent detached short note classified by the single observer as ORDINARY_SCRIPT_LIKE, visually distinct from the lighter main-script-like writing around the curved perimeter. No COMPLETE_VISIBLEdetachedMAIN_SCRIPT_LIKEcentral-caption candidate meets the registered definition. P1passes within this visual-classification scope; P2fails within the fixedcontexts. This establishes limited operational unreadiness, **not the absence of native captions everywhere** or a rejection of calendar/name hypotheses.

## Sources and observations

Only cached E350canonical Yale JPEGs are used: separatef71r and the compound71v/72rTRAINspread. Every five focalobject box from the old frozen inventory is expanded mechanically by half its width/height before views. Fiveexactcrops are each viewed once with original detail requested; UIscaling is not independently measured. No extra view, zoom, rotation, enhancement, OCR, wordreading, dictionary, newrequest, source replacement or taxonomyregrading. Compoundobjects retain physicalleft-to-right order, without foliomappingfrom their appearance.

| Fixed context | Detached central note | Main-script-like writing | Certified native-caption candidate |
|---|---|---|---|
| f71r focalobject | Ordinary-script-like | Curved perimeter path | None |
| Compound focalobject1 | Ordinary-script-like | Curved perimeter path | None |
| Compound focalobject2 | Ordinary-script-like | Curved perimeter path | None |
| Compound focalobject3 | Ordinary-script-like | Curved perimeter path | None |
| Compound focalobject4 | Ordinary-script-like | Curved perimeter path | None |

The central notes look like compact darker horizontal writing groups, with different ductus from surrounding loop/raised-stroke forms. Their placement is low inside the central depiction area. These observations do not date a hand, identify a language, transcribe a month, or certify glyph boundaries. Exactwords/characters are deliberately unrecorded. The perimeter group is recorded as running/curved rather than a detached central caption; its fullstart/end and tokenreading remain unverified. Coarseboxes are location aids, not segmentation masks.

Otherpossible referents remain: wholecompartment, central composite, individual depicted member, period/position/descriptor, surroundingfigures/stars or somethingelse. Plant-like details and multiplecentralfigures also prevent proximityalone from assigning a note to one object. A hole in compoundcontext2shows an unresolved underlay already noted in E350; its ownership/letters are not interpreted or used as features. The exposurelog preserves that repeatedincidental layer, rather than guaranteeing every visiblepixel belongs to a certifiedTRAINleaf. No protectedpage is requested or nativeword extracted.

## What this means for the calendar clue

The simplest direct route—treating an obvious centralnativecaption as a month/sign name—is not ready in these inspected contexts. The visibly different note cannot be declared a decodedVoynichword. EarlierLR035documentary descriptions of additions remain separate evidence, not a date inferred from these images. A calendar subject can still constrain diagramrole or ordering, and a main-script ring might concern it; neither establishes a one-word correspondence or intendedcalendar vocabulary. H013remains open beyond this narrow candidate definition, and originalE350taxonomic failures/E353/E373unknownbindings remain unchanged.

All five contexts are previously exposed discoveryTRAIN, E329excluded, and observed by one primed nonexpert. They are not independent confirmations or a representative frequency sample. Computationalaudit checks exactcachedbytes/dimensions, mechanicalgeometry, everycrop viaarrayslicing, view/exposure records and fixedgatelogic. It shares the JPEGdecoder and cannot independently validate handwritingstyle or semanticinterpretation. Bothguards clean. NoGPU/Azure, model fitting, publication/contact or E532archive/image decoding. The separately notified rawsource transfer continues.

## Next step

Keep centralnotes, circulartext and peripherallabels as separate physicalroles. Seek independentinscription-reading/association evidence before imposingmonthnames, plantnames or other cribs. Continue exactTRAINraster/frame work for actualwritingunits; do not widen this closedviewbudget until a desirablecaption appears.

## Plain-language explanation

**Question.** Do the calendar-like pictures give us clear unknown-script captions that we can match to month names?

**Approach.** We inspected five fixed regions from already saved training images and kept centralnotes separate from writing around the pictures. We did not translate or assign monthnames.

**Findings.** Each has a short centralnote that looks different from the main unknownwriting. The main-script-like writing follows a curved perimeter. We could not certify a suitable isolatednativecaption.

**Limitations.** This was one nonexpert observer on five already familiar regions. We have not dated the notes or proved their meanings, and other captions may exist elsewhere.

**Next step.** Establish which originalwriting refers to which element before fitting calendarwords, while continuing physicalwriting-unit work.
''',encoding='utf8')
dump(Path('results/E543/retention_validation.json'),dict(status='pass_computational_candidate_readiness_failed',native_manual_views=5,new_requests=0,ordinary_note_contexts=5,certified_mainlike_central_caption_candidates=0,single_primed_observer=True,independent_visual_validation=False,uncertain_underlay_exposure_preserved=True,no_name_or_translation=True))
print(dict(sealed=seal('E543',report,'E543 fivefixedcachedTRAINcentralcontexts:ordinary-script-like notes5, certifieddetachedmain-script-like captions0; P1observerPASS/P2fixedscopeFAIL. Geometry/pixels/exposures audited, uncertainholeunderlay retained; no word/month/name assignment.', [], 'Bounded primed central writing-role readiness, computational verification distinct from visual interpretation',bindings)))
