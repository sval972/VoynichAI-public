from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E488_preregistration.json');f=load('data/metadata/E488_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
s=load('results/E488/v1/summary.json');a=load('results/E488/v1/independent_source_audit.json');obs=load('results/E488/v1/observer_record.json');assert a['status']=='pass' and a['source_ready'] and obs['manual_views']==1 and not obs['tool_resize_notice']
check_guard('E488_NEXT_FACE_ACQUISITION');check_guard('E488_NEXT_FACE_AUDIT')
report='reports/E488_JAINA_NEXT_FACE_WRITING_READINESS_REPORT.md'
Path(report).write_text('''# E488 — The next fixed Jaina face provides coarse primary-writing evidence

P1source/display audits pass. P2coarse primary-writing readiness supported: the next exact1vface has dense dark handwriting in its left field and a colored illustration in its right field. Short upper horizontal strokes recur. This primed observer does not assign letter identities, word divisions, reading direction, illustration identity, sounds or language from the pixels. InstitutionalJainanāgarī/Prākrit/date assertions remain source metadata. No comparative native measurement: H012is neither confirmed nor refuted.

One fixed imageGET, HTTP200/no redirects,3,025,220bytes. Actual3999×2435server derivative accepted under the separately declared outcome-informed raster tolerance. E486exactwidth refusal unchanged; no original-frame mapping and no claim that it meets the former4000width gate. Its own info record was not requested; complete manifest dimensions identify the selected resource, but service-specific constraints remain unknown. [Exact source request](https://iiif.bodleian.ox.ac.uk/iiif/image/01fbf052-e004-404a-828b-c7aef6d8b3b1/full/4000,/0/default.jpg) is linked from the retained receipt rather than interpreted as a new manuscript origin.

Ten reused selector/reader fixtures pass; outputs frozen before independent direct rawmanifest/header/checksum/OpenCVaudit of9,737,565RGBpixels. Display1800×1096replays exactly with sharedPillowresampler. Exactlyone originaldetail wholepageview,no implicitresize notice, no crop/contrast/rotation/native/protected views. Acquisitionbody6.53seconds/guard9.01seconds; audit3.06seconds, no physicalstorageevents. No further leaf search or Azure/model change.

Together withE487the sources now provide two coarse historical handwriting prototypes, though the Śāradā leaf is damaged and tentatively dated. They are not representative historical-script inventories or evidence of Indian Voynich language. Next define source-free joining/feature controls before any native comparison; continue the separate decipherment mechanism/key prediction work.

## Plain-language explanation

**Question.** Does the next fixed face after the decorative frontispiece contain usable handwriting?

**Approach.** We checked only that next face, preserving the exact source and viewing the whole page.

**Findings.** It contains a substantial writing field, with repeated short upper horizontal strokes. We now have two documented historical samples to study.

**Limitations.** This does not decode Voynich or identify its language. One-page observations and shared stroke shapes are weak evidence; our samples are later and unblinded.

**Next step.** Test precisely defined joining features with controls, while pursuing decoding models that must predict additional text consistently.
''',encoding='utf8')
# Bind the source citation to the actual frozen receipt rather than a manually recalled identifier.
t=Path(report).read_text(encoding='utf8');r=load('results/E488/v1/receipt.json');t=t.replace('https://iiif.bodleian.ox.ac.uk/iiif/image/01fbf052-e004-404a-828b-c7aef6d8b3b1/full/4000,/0/default.jpg',r['url']);Path(report).write_text(t,encoding='utf8')
dump(Path('results/E488/retention_validation.json'),dict(status='coarse_primary_writing_ready',manual_views=1,native_views=0,known_historical_views_total=3,H012_tested=False,outcome_informed_raster_tolerance_disclosed=True))
print(dict(sealed=seal('E488',report,'E488 nextfixedJaina1vhascoarseprimarywriting/recurrentshortupperstrokes;oneview,3,025,220bytes/9,737,565pixels audited. Threehistoricalviews total, no native/H012confirmation.', ['tools/E484_manifest_leaf.py','tests/test_E484_manifest_leaf.py','tools/E464_capped_metadata.py','tests/test_E464_capped_metadata.py']+[q.as_posix() for q in Path('data/raw/E488_Jaina_next_face').iterdir()],'Fixed next-face source and exploratory writing readiness, no script/language inference',bindings)))
