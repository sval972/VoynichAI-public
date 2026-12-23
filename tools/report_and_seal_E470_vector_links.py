from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E470_preregistration.json');f=load('data/metadata/E470_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E470/v1/summary.json');a=load('results/E470/v1/independent_word_vector_audit.json');assert a['status']=='pass';check_guard('E470_WORD_VECTOR_LINKS');check_guard('E470_WORD_VECTOR_AUDIT');report='reports/E470_DOCUMENTED_WORD_VECTOR_LINK_REPORT.md';Path(report).write_text('''# E470 — All nineteen numeric word hints link exactly to source baseline endpoints

P1/P2/P3pass as source-representation checks. Every19gallow record has exactlyone tokenVec match by BOTHgallowIdandtokenIdx; its four-number wordVec equals[a0,a1,e0,e1] exactly as source decimals. All47numeric vector records retained, including28without gallow links. No source token/class/attribute/shape/review strings or images accessed for this experiment.

This links the wordVec representation to the token endpoints used by the pinned E433placement source's declared baseline-angle calculation. It gives a documented source convention for a later hypothesis, not independently established physical direction, stroke order, word boundaries or linguistic meaning. E463's predicted inclination-as-baseline failure0/19remains unchanged; no90degreeoffset or other angle rescue. A glyph's inclination and a word-baseline hint need not be the same quantity, but the actual inclination role is not newly determined.

Sixteen fixtures pass (sixlink/fourchain/sixprojection). Independent exact-source field/link reconstruction,3×3rational matrix composition and complex-phase angles reproduce all19links/47vectorrecords and every projected endpoint/direction. The original E456candidate remains refused under its keypoint gates; separate E458/E461pixel evidence supports using that candidate in exploratory projection. Exact rational application of estimated coefficients is not physical exactness. Author pixel-edge convention/version/processing uncertainty persists.

Completed outputs bound before audit. Producerbody0.21seconds, guardedproducer/audit3.02/3.03seconds, physicaleventsnone. TRAINonly, no pixels/labels/new native or protected text, corpus/model changes, GPU/Azure/network/contact/publication/reset. Source angular/grouping conventions are not sound values or intrinsic units.

Next freeze one same-ID1 whole-context baseline overlay from the unchanged polygon and linked endpoints, with no text labels, to inspect whether the hint follows the writing vicinity. Then qualify known-source oriented-region sampling before a native weak-annotation word/image canary; do not infer reliable word segmentation or translation from these numeric links alone. Parallel narrow compound peripheral-label tests remain possible without new images.

## Plain-language explanation

**Question.** Is there another documented way to describe the direction of the writing after the earlier angle interpretation failed?

**Approach.** We matched the19shape records to their source word vectors using exact IDs and compared every coordinate.

**Findings.** All19match exactly. The linked endpoints correspond to the baseline representation used by the source's placement code.

**Limitations.** This is agreement inside the annotation system, not independent proof of writing direction or word boundaries. The earlier failed angle interpretation stays failed.

**Next step.** Inspect one fixed baseline overlay against original handwriting and test oriented cropping on known examples before relying on the hints for a word reader.

[Protocol](../experiments/E470_NUMERIC_WORD_VECTOR_LINKAGE_PROTOCOL.md), [summary](../results/E470/v1/summary.json), [independent audit](../results/E470/v1/independent_word_vector_audit.json).
''',encoding='utf8');dump(Path('results/E470/retention_validation.json'),dict(status='pass_source_numeric_vector_links',supported_exact_links=19,all_vectors=47,physical_direction_or_word_truth=False,manual_views=0,E463_negative_unchanged=True));print(dict(sealed=seal('E470',report,'E470all19wordVec hints exactlylinkto47sourcebaseline records byjointIDs;16fixtures/exactchain/complexangle audit pass. Documentedsource convention, no physicaldirection/wordtruth;E463failureunchanged.', ['tools/E470_numeric_links.py','tests/test_E470_numeric_links.py'],'Numeric-only source baseline linkage, no image/transcription/physical unit truth',bindings)))
