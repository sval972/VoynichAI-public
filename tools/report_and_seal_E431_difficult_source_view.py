from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E431_preregistration.json');verify_bindings(p['bindings']);a=load('results/E431/v1/independent_retention_audit.json');assert a['status']=='pass';check_guard('E431_PREPARE_SOURCE_VIEW');check_guard('E431_SOURCE_RETENTION_AUDIT');report='reports/E431_FIXED_DIFFICULT_TRAIN_SOURCE_VIEW_REPORT.md'
Path(report).write_text('''# E431 — Difficult source line has substantial background height

V1 exact source/pixels/role PASS; V2 recorded one-whole-original view PASS; V3 physical image-to-label correspondence UNKNOWN. One outcome-motivated, primed same-observer inspection of originalrow16 only. No new transcription, exact glyph count or source-label truth certification.

Original RGB3,396x526 image is preserved raw `results/E402/v1/raw_train_images/row_16.bin`, SHA256e0b07d03ab83a75c38b130e6c320b694289a7b46e80efb53f644c2ed782709e6. LosslesswholePNG `results/E431/v1/whole_original_row16.png` SHA2566d4c66b30c87a4a1e6a2b92fcd5400b13137b7f1e0c5130ef58b1c57dafe54f7; exact pixelmode/dimensions/values independently match. E401roleTRAIN unchanged; no freshParquetdecode or extra source row. Exactlyone requested original-detail view returned original detail, whole image visible; receipt documents the tool call rather than providing independent UI telemetry.

Observation: one principal approximately horizontal writing band crosses the upper portion of the frame. Broad lightly textured paper lies below it. Irregular black exterior appears along the top and lower edges, including a larger lower-left wedge and other bottom regions. Main writing occupies substantially less than the full image height; no precise ink-height estimate or per-character boundary was measured. A second principal text band is not visibly supported in this view. No rotation, crop, filtering, enhancement, OCR or additionalzoom.

Inference: uniform resizing of the full526pixel frame to120height can make the writing smaller than the nominal model height suggests. This is a geometrical possibility and supports a controlled layout question, not proof of the cause of86baseline errors. The viewer does not establish exact physical correspondence for the109-codepoint target. Exact extractionversion/black-exterior function/annotation truth remainUNKNOWN. A visibly large margin does not authorize cropping until a source-grounded rule or separately qualified experiment is specified.

E430's extraT and degraded recognition remain unchanged. Do not regrade it or search width factors. A next known-layout control can change vertical content scale while holding horizontal support/time budget constant, using fixed known sources and constant-background comparisons; any such manipulation must be declared ours, preserve the original, qualify pixels/arithmetic and retain degradation. This tests reader sensitivity rather than inferring a Voynich unit map. In parallel retain the need for source-supported physical constraints and historical abbreviation alternatives.

Independent audit verifies frozen inputs, exactlosslesspixels, role/source bindings and the recorded one-view/observation fields. It does not verify this observer's visual interpretation or make it blind. Preparationguard2.97seconds/auditguard3.04seconds, clean physicalevents. No GPU/Azure/native/protectedimage/labelcorrection/model execution/contact/publication. Earlier source failures and all original results remain preserved.

## Plain-language explanation

**Question.** Is there something visible about the unusually difficult line's image layout?

**Approach.** We looked once at its full original image, with no cropping or enhancement, and saved the observations separately from the existing labels.

**Findings.** The writing is near the top of a much taller frame. Much of the image below it is paper or exterior area. Resizing the entire frame may therefore make the actual writing small.

**Limitations.** This single primed view does not certify every letter or prove why the reader failed. We have not established what created the exterior regions. It does not decipher Voynich.

**Next step.** Test a clearly specified layout effect on known writing while keeping the available horizontal output slots unchanged. Keep the original images and negative results intact; seek physical evidence before assigning native units.

[Protocol](../experiments/E431_FIXED_DIFFICULT_TRAIN_SOURCE_VIEW_PROTOCOL.md), [frozen observations](../data/metadata/E431_observations_v1.json), [retention audit](../results/E431/v1/independent_retention_audit.json).
''',encoding='utf8')
dump(Path('results/E431/retention_validation.json'),dict(status='pass',V1=a['V1'],V2=a['V2'],V3='UNKNOWN',new_transcription_created=False,source_pixels_preserved_exact=True,manual_views=1,primed_same_observer=True,no_native_protected_or_label_changes=True))
note='E431 oneoriginalrow16knownTRAINview:V1/V2PASS/V3physical labelcorrespondenceUNKNOWN. Oneupperwritingband/substantialbackgroundheight/blackexterior observed, no exactinkheight/transcription/crop. LosslessRGB3396x526pixels/sourcehash/roleexact; sameprimedobserver/notindependentpaleography. Next separatelyqualifiedknownlayoutcontrol holdinghorizontal timing fixed, plusphysicalsourceconstraints;E430failures unchanged.'
print(dict(sealed=seal('E431',report,note,[],'One primed whole-original known-TRAIN source view with uncertain physical correspondence',p['bindings'])))
