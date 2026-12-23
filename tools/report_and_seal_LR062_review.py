from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for s in ['data/metadata/LR062_preregistration.json','data/metadata/LR062_ordinary_article_binding.json','data/metadata/LR062_observation_freeze.json']:bindings.update(load(s)['bindings'])
verify_bindings(bindings);check_guard('LR062_INDEPENDENT_REVIEW_SCOPE_AUDIT');assert load('results/LR062/independent_review_scope_audit.json')['status']=='pass_bounded_primary_optical_review_scope';o=load('data/metadata/LR062_review_observations.json');report='reports/LR062_PRIMARY_OPTICAL_INTERPRETATION_REPORT.md';assert not Path(report).exists();Path(report).write_text(f'''# LR062 — Optical evidence needs layer controls; keep the next extension bounded

The reviewed primary source is Lisa Fagin Davis's [September 8, 2024 article]({o['source_URL']}). Source-derived summary (65 words):

{o['source_derived_paraphrase']}

P1 and P2 pass for explicit technical cautions and alternative physical interpretations. These are attributed source statements, not our replication or a material assay. We did not render source illustrations or adopt proposed readings, hand identifications, chronology, marginal correspondences or broad cipher-family rejection as established facts. Filename-to-wavelength interpretation and material chemistry remain unestablished here. A documentary page-label discrepancy, 101v2 versus the collection's 102v1 label, remains unresolved and did not change any corpus identifier.

Our next decision follows from the observational limit. E567 supports only an appearance judgment for the selected TRAIN mark. A further optical comparison will be limited to two fixed raw filename labels and that same target, with independent file/header/geometry checks. Its question is whether visibility changes, not whether an invisible connector is physically absent. No extra band or target will be added simply to find a pleasing result. Reverse/facing-page controls are necessary before attributing a feature to an ink layer. After this bounded optical extension, return to known-source decoding controls that represent unit uncertainty, instead of requiring perfect segmentation first. This is a research-plan choice, not an additional experiment already run.

The README's September 11 permalink first produced a web-reader error, then ordinary HTTP404. Both failures remain. The already retained author-category link supplied the successful September 8 canonical article on the third and final permitted open. No guessed URL or search query. Three text finds completed; all remaining budget is closed. Four HTML-reader fixtures passed, but that reader never extracted a real article because its request returned404; successful review uses the saved web representation, not claimed original HTML bytes. Independent audit checked hashes/bindings, operation ledger, clause support, summary word count and documentary-only exposure boundaries. Source examples include protected/unlocated pages, but no corresponding corpus feature or fresh anchor was adopted. All physical disk guards are clean; no image/media asset, GPU/Azure, contact, publication or new native experiment.

## Plain-language explanation

**Question.** What precautions should guide the next use of the optical photographs?

**Approach.** We reviewed the primary discussion and kept its claims separate from our own evidence.

**Findings.** Better visibility still needs checks for misleading features.

**Limitations.** This review does not establish what caused the mark we saw.

**Next step.** Compare only two additional fixed file labels, then return to decoding experiments that can carry uncertainty about writing units. No translation or breakthrough is claimed.
''',encoding='utf8');dump(Path('results/LR062/retention_validation.json'),dict(status='pass_bounded_primary_review_and_strategy',P1=o['P1'],P2=o['P2'],queries=0,opens=3,finds=3,unresolved_physical_layer_and_chemistry=True,next_optical_extension_maximum_additional_band_labels=2,no_new_native_experiment=True));extras=['src/corpus/primary_article_text.py','tests/test_primary_article_text.py']+[s.as_posix() for s in Path('literature/raw/LR062').rglob('*') if s.is_file()];print(dict(sealed=seal('LR062',report,'LR062 primary optical cautions reviewed; layer/chemistry/reading claims remain unadopted. Bad README permalink404 preserved, observed canonical link used within3opens/3finds. Bound next optical extension to two labels, then latent-unit known controls.',extras,'Primary documentary interpretation and bounded strategy, no new native experiment',bindings)))
