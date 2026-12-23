from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E550_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E550_native_input_binding.json')['bindings'],**load('data/metadata/E550_observation_freeze.json')['bindings']};verify_bindings(bindings)
for tag in ['E550_SOURCEFREE_CONTACT_SHEET_QUALIFICATION','E550_FIXED_FIFTEEN_TRAIN_CONTACT_SHEETS','E550_INDEPENDENT_CONTACT_SHEET_PIXEL_AUDIT']:check_guard(tag)
obs=load('data/metadata/E550_physical_observations.json');g=load('results/E550/v1/observer_prediction_grades.json');a=load('results/E550/v1/independent_inventory_pixel_audit.json');assert a['status']=='pass' and g['ready_count']==9 and g['specified_geometry_count']==5 and g['P1'] is False and g['P2'] is True
report='reports/E550_F1R_PHYSICAL_CONNECTION_INVENTORY_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E550 — Category-hidden TRAIN shape inventory; isolated-box readiness fails

One primed nonexpert observer records writing-like ink and adequate contexts for all15fixed image210 annotations. Six cores include visibly cut/connected edge ink, including neighboring fragments; only9meet the registered no-edge condition. **P1atleast12readyrows: FAIL.** Five rows show the specified shared upperpath with two downward projections. **P2atleast2suchrows: PASS as a descriptive observer result only.** No character counts, character expansions, writing order, sounds, reading or manuscript language are established.

The five positive geometry rows are1429,1431,1601,1602,1603. The first two have tall paired stems sharing an upper loop/crossbar; the latter three have a lower horizontal path/projections and an apparently separated small upper mark. Apparent gaps may conceal faint connections; they are not proof of no connecting ink or of pen lift. Ten other rows contain low arches/lobes and rightward curved endings, with earlier-body attachment to the upper arc unresolved. Those alternatives remainUNKNOWN rather than certified absent. Several examples visibly recur, but the samepage/public shape selections are dependent and biased.

Three fixed contact sheets, five consecutive numericannotationIDs each, were viewed exactly once at originaldetail, with no tool resize notices. Contexts remain nativepixels and coredisplays exact4xnearest-neighbor repetition. Firstannotation repeats E548exposure, all originalf1TRAIN. No source graph/category labels, character strings, OCR, dictionary or transcriptions were opened. Visible white padding and ID labels are explicitly derived displaypixels. The knownallograph names were not used to grade physical rows.

Six source-free layout fixtures and pre-native geometry arithmetic qualify the display mechanism; all15contexts fit the frozenpadding without clipping or fallback. After observations were frozen, independent scalar audit checked {a['pixels_checked']:,} rawcrop/contact-sheet pixels, geometry provenance and exposure counts, importing no production crop/repeat/contact-sheet routines. Shared Pillow decoding remains disclosed. The audit verifies the images, not the observer's paleographic interpretations. All physicalguards clean, CPUonly/noAzure; viewbudget exhausted.

The original [Davis2020 study](https://repository.upenn.edu/bitstreams/6ba8dfa4-0ee1-4b73-a98d-b24f99320a3e/download), already reviewed in LR027, motivates keeping stroke/loop/crossbar description separate from reading. This inventory does not replicate expert hand assignments or adopt the third-party dataset as glyph truth. A single letter may have a crossbar and several downward projections. The supplied shape boxes are demonstrably not all isolated clean units under the registered edge criterion, so they cannot silently become primitive-character training gold. H012constrained composition and any Indic origin remain untested; shape recurrence alone is insufficient.

## Plain-language explanation

**Question.** What physical connections are actually visible inside these annotations, before we learn the annotator's category names?

**Approach.** We inspected all15preselected boxes on three fixed sheets, recording visible features and uncertainty without reading or naming characters.

**Findings.** Several shapes recur, and five show a clear shared-path structure. But six boxes also cut through visible ink, so the assumption that most boxes cleanly isolate one unit failed our test.

**Limitations.** Multiple strokes or branches can belong to one letter. Apparent gaps may hide faint ink. This is one observer on one deliberately selected page, not independent evidence of language, ancestry or decipherment.

**Next step.** Separately check what the dataset's category names actually describe, while retaining these frozen observations. Design repeated-connection tests that distinguish a whole sign, compound, detached mark and neighboring ink instead of assuming the annotation supplies those answers.
''',encoding='utf8')
dump(Path('results/E550/retention_validation.json'),dict(status='pass_preserved_observer_predictions_and_pixel_audit',P1=g['P1'],P2=g['P2'],ready_rows=9,specified_geometry_rows=5,manual_views=3,categories_unread=True,primitive_units_or_Indic_connection_established=False))
print(dict(sealed=seal('E550',report,'E550 categoryhidden15TRAINcontexts:9cleanedge-readinessrows/P1FAIL;5sharedpathgeometryrows/P2observerPASS. Threeviews/pixelsaudited; no primitiveunit, hand, language or meaning truth.', ['src/imaging/fixed_contact_sheet.py','tests/test_fixed_contact_sheet.py'],'One selected TRAIN-page physical-shape inventory, with failed isolated-box readiness and unresolved primitive units',bindings)))
