from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E530_preregistration_v2.json');f=load('data/metadata/E530_output_binding_v2.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);assert load('results/E530/v2/independent_pixel_intersection_audit.json')['status']=='pass';check_guard('E530_COORDINATE_COUNT_V2');check_guard('E530_PIXEL_INTERSECTION_V2_AUDIT');old=load('logs/storage_resume_2026_10_03/E530_POSITIVE_COORDINATE_ARITHMETIC_guard.json');assert old['worker_returncode']==1 and not old['storage_events'];s=load('results/E530/v2/summary.json');report='reports/E530_RESTRICTED_COORDINATE_ARITHMETIC_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E530 — Restricted coordinate arithmetic qualifies; no raster is verified

Eight fixtures and the complete finite integer/half-step domain pass the independent pixel-unit-square intersection oracle. All1,556 finite cases return exactly the pixels intersecting the continuous top-based rectangle. The function supports only finite positive in-frame rectangles, integer dimensions and exactlyzero rotation. It reverses vertical coordinates using the E529 version-specific source formula, then applies an explicitly declared floor/ceil containing rectangle. It does not clip, resize, rotate, reproduce IIP thumbnail rounding or validate image bytes.

The original preregistration contained a planning-count error. V1 passed eight fixtures but stopped at its count assertion before writing the finite matrix or applying TRAIN geometry. Integer domains W,H1..4 contain400cases, not1,225; half-step domains W,H1..3 contain1,156; the total is1,556, not2,381. The original protocol/code/logs and failed count prediction remain unchanged. A separately registered v2 corrects counts and output paths only, retaining the exact domain, function and oracle. The grid was not expanded to make the earlier number true.

All640existing permitted TRAIN geometry records fit this restricted arithmetic domain. Their candidate boxes are retained; this does not establish actual pixel-frame correspondence, annotation truth, character boundaries or sounds. A future raster candidate is frozen by numeric folio/side/panel/image/annotation order: f1r, image210, annotation1421. No image or category label was seen to choose it. That page and the public annotation are discovery material, not fresh confirmation.

The audit independently checks every finite pixel set, all640source-domain decisions and the fixed selection. The v1 guard records return1 without physical events; both v2 guards close cleanly in aboutthree seconds. No source labels, new SQL values, image pixels, download, GPU/Azure or external contact. Exact runtime/raster identity remains unverified despite the qualified arithmetic.

Next measure transfer/resume readiness for the pinned large image bundle, then establish a bounded exact-raster acquisition and TIFF/dimension/orientation gate before any view or physical inference. Existing protected/refused image IDs remain excluded from decoding. No plot or crop has been generated.

## Plain-language explanation

**Question.** Can we convert the stored boxes into top-based image coordinates without arithmetic or edge errors?

**Approach.** We checked a complete small grid against an independent pixel-overlap calculation, then applied the same restricted rule to permitted training boxes.

**Findings.** The arithmetic agrees in all tested cases. A mistake in our expected test count was caught and corrected in a separate preserved version; the test domain did not change.

**Limitations.** Correct arithmetic does not prove that the box refers to the exact picture we have, or that its contents form one character.

**Next step.** Verify source-image transfer and exact raster metadata before displaying the first preselected crop.
''',encoding='utf8')
dump(Path('results/E530/retention_validation.json'),dict(status='pass_arithmetic_v2_count_failure_preserved',fixtures=8,complete_finite_cases=1556,TRAIN_domains=640,future_candidate=s['first_future_raster_candidate'],native_pixels=0,raster_identity_unverified=True))
print(dict(sealed=seal('E530',report,'E530 preserves failed v1 planning count; unchanged-domain v2 qualifies8fixtures/1556pixel-oracle cases and640TRAINcandidate boxes. Future fixed f1r/image210/annotation1421, no pixels; raster/runtime/primitive truth unverified.',['src/imaging/archetype_positive_box.py','tests/test_archetype_positive_box.py'],'Restricted coordinate arithmetic and fixed future selection, not raster verification',bindings)))
