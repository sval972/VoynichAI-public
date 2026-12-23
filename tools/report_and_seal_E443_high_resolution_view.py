from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E443_preregistration.json');f=load('data/metadata/E443_pre_view_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E443/v1/independent_high_resolution_audit.json');s=load('results/E443/v1/summary.json');local=load('results/E443/v1/local_geometric_checks.json');dup=load('results/E443/v1/local_duplicate_diagnostic_after_views.json');assert a['status']=='pass' and a['P3']['association']=='ILLUSTRATION';check_guard('E443_HIGH_RESOLUTION_PREPARATION');check_guard('E443_HIGH_RESOLUTION_AUDIT')
report='reports/E443_FIXED_HIGH_RESOLUTION_TRACE_VIEW_REPORT.md';Path(report).write_text('''# E443 — Image matching is accurate; candidate letter label remains unsupported

P1, P2 and P4 pass within their mechanical/diagnostic scopes. The same fixed candidate viewed at institutional resolution lies over an illustrated brown element beside green paint, according to the same primed observer. Exact outline-to-ink correspondence and physical script-unit identity remain UNKNOWN. The candidate is NOT_READY as a letter label. This distinguishes image-to-image alignment from annotation-to-letter truth and does not refute the whole annotation source.

The unchanged candidate is region-1 ID1/source-index0 with the same viewer context[1296,802,1395,898]. E442's frozen fitted map transfers this context to the institution image; no scale/offset refit, alternate candidate or post-view crop. Six projection fixtures, five display fixtures and15rectangle fixtures pass. Estimated JSON coefficients are applied as exact rational decimals, which makes the declared arithmetic reproducible without claiming physically exact estimates.

E442 feature coordinates are integer pixel centres; E439 displays use continuous pixel edges. The registered conversion is edge_map(v)=centre_map(v−0.5)+0.5. It shifts the estimated map by about−0.968institutional pixel in each axis relative to directly treating edge points as centres. Both conventions are recorded as a sensitivity diagnostic; only the preregistered edge convention was displayed. The author's actual coordinate convention remains unverified.

Five E442 geometric-check pair records fall in the fixed context. Their institutional residual median is0.315543pixel, p95 0.497835pixel and maximum0.539140pixel, without nearest-point expansion or fitting. An explicitly exploratory post-view duplicate check finds four distinct exact source locations: two records share a location and residual. The primary five-record gate remains unchanged; neither five nor four is asserted to be an independent statistical sample or a calibrated error bound.

Observation from exactly two fixed views: the crop has brown decorative outlines beside green paint above a separate handwritten line. The frozen magenta polygon encloses a flared brown part of the decorative area rather than clearly bounding a mark in the lower writing. Increased source detail makes the decoration association more plausible; no letter name, transcription, stroke count, sound or meaning is assigned. Exact tracing-to-ink agreement remains UNKNOWN because the original tracing crop/frame and author convention are unbound.

Inference: the closely checked viewer-to-Yale image relation does not repair the source tracing-to-viewer relation. The candidate cannot be adopted as a native training label under the tested published transform. A wrong original tracing crop, source-coordinate mismatch or mistaken unit interpretation remain possible; this one view cannot identify which explanation is correct. E439's earlier low-resolution UNKNOWN remains preserved as its original result.

Preparation artifacts, local diagnostics and fitted projection were bound before views. The audit uses independent integer rational-pair arithmetic for every coefficient/vertex/context corner, independently reconstructs local scalar residuals and checks exact institutional crop pixels, display quantization, integer replication and view scope. JPEG decode/line renderer share Pillow; visual judgment is not independently verified. Preparation body1.35seconds; prepare/audit guards2.97/3.04seconds, no physical storage events.

No new source transfer, native/known-script protected value, original pixel edit, image enhancement, OCR, classification/transcription consultation, corpus/tokenization change, model update, GPU, Azure, contact, publishing or reset. Next: a separately registered single request for the explicitly documented region-1 processed reference tile, solely to test source availability/dimensions. A processed tile would be coordinate provenance evidence, not physical ultraviolet acquisition or letter truth. If unavailable, preserve the gap and seek another independently grounded physical-unit route.

## Plain-language explanation

**Question.** Does the same published outline look like a letter when viewed in the more detailed institutional picture?

**Approach.** We transferred the previously selected outline using the checked image map, accounted for pixel-coordinate conventions and inspected exactly one fixed area.

**Findings.** Nearby picture details match closely, but the outline appears over decoration beside the writing. We cannot responsibly use it as a letter label. We also found that two nearby matching records represent the same location.

**Limitations.** This is one example viewed by the same observer. The tracing file's original crop is still unverified, so the problem could be its frame rather than the annotation itself. No translation or general rejection of the source follows.

**Next step.** Look for the exact reference crop used by the tracings. Without a verified link to the ink, these outlines should not drive a decipherment model.

[Protocol](../experiments/E443_HIGHER_RESOLUTION_FIXED_TRACE_VIEW_PROTOCOL.md), [original institutional crop](../results/E443/v1/institutional_original_context.png), [diagnostic](../results/E443/v1/institutional_fixed_alignment_diagnostic.png), [local checks](../results/E443/v1/local_geometric_checks.json), [observations](../data/metadata/E443_visual_observations_v1.json), [independent audit](../results/E443/v1/independent_high_resolution_audit.json).
''',encoding='utf8')
dump(Path('results/E443/retention_validation.json'),dict(status='pass_display_and_local_geometry_with_candidate_unit_unbound',P1=a['P1'],P2=a['P2'],P3=a['P3'],P4=a['P4'],local_pair_records=local['count'],distinct_exact_source_positions=dup['distinct_exact_source_positions'],institutional_context_box=a['institutional_context_box'],manual_views=2,physical_unit_readiness='NOT_READY',script_identity_sound_meaning='UNKNOWN'))
extras=['tests/test_E443_fixed_projection.py','tests/test_E439_display_coordinates.py','src/imaging/annotation_geometry.py','tests/test_annotation_geometry.py'];note='E443 fixed ID1 institutional view:26fixtures/rational projection/local pixel checks/display audit pass; five nearby pair records/four distinct positions median0.316px/p95 0.498px. Same primed observer sees candidate over decoration; exact outline/script unit UNKNOWN, NOT_READY. Two fixed views/no refit; next one documented reference-tile availability check.'
print(dict(sealed=seal('E443',report,note,extras,'Exact higher-resolution display/local correspondence qualified; candidate label remains physically unbound',bindings)))
