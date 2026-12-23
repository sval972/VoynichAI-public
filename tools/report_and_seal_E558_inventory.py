from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for path in ['data/metadata/E558_preregistration.json','data/metadata/E558_request_binding.json','data/metadata/E558_observation_freeze.json']:bindings.update(load(path)['bindings'])
verify_bindings(bindings);check_guard('E558_TWO_F1R_METADATA_LISTINGS');check_guard('E558_INDEPENDENT_F1R_METADATA_AUDIT');a=load('results/E558/independent_metadata_audit.json');assert a['status']=='pass_scoped_f1r_metadata_audit';o=load('results/E558/observed_child_metadata.json');assert o['P1'] and len(o['f1r_metadata_candidates'])==42
report='reports/E558_F1R_OPTICAL_FILE_METADATA_REPORT.md';assert not Path(report).exists();Path(report).write_text('''# E558 — Forty-two f1r file candidates, pixels still unopened

The two fixed f1r folder listings return four processed-image rows and 38 raw-TIFF rows. All 42 observed rows have explicit full-page f1r filename metadata under the unchanged case/prefix/zero-padding policy. P1 passes for file-like rows in both folders; P2 passes for explicit f1r metadata candidates. These are candidate identities, not verified file formats, illumination bands or page contents. We do not claim that either HTML listing is exhaustive.

Exactly two bounded verified-TLS metadata GETs completed, with no retry, deeper traversal, preview, thumbnail, file download or protected-page payload. The unchanged E557 v2 reader was already qualified with ten source-free fixtures. Rows, raw HTML, headers, receipts and hashes were frozen before a separate audit checked all 42 ID/name/folio associations and both source requests. Audit definitions were copied unchanged from the frozen independent E557 element-tree audit; they share HTML tokenization but not production association logic. No image pixels were decoded or manually viewed. Both physical disk guards remain clean.

The raw names include repeated numbered series and codes resembling illumination/filter descriptions. The processed names include transformation-like suffixes and selected-region labels. Those are observations about literal names; their physical meaning has not been established. We have not inferred calibration, common geometry, color truth, band independence or a faint physical connector from them. The collection README is a useful next documentary source. File-size fields and source headers still need an explicit scope before acquisition and frame admission.

The exact public metadata sources are the [processed f1r folder](https://drive.google.com/drive/folders/1_J_2ukEJwknW7a2p8NnseypSwTyM28_I) and [raw f1r folder](https://drive.google.com/drive/folders/1h6eXHnTJoo2BIuthnKBlZmtO564Q86kN). Original spellings, accessibility suffixes and IDs remain in the frozen machine-readable inventory. No word, glyph, sound, language or translation follows from this availability result.

## Plain-language explanation

**Question.** What files are actually listed inside the two folders labeled f1r?

**Approach.** We downloaded only their file listings and independently checked each name against its own ID.

**Findings.** There are 42 observed candidates: four processed pictures and 38 files described as raw TIFFs. Their names suggest several imaging conditions, giving us a plausible way to look for faint marks.

**Limitations.** We have not opened any of those images. Different-looking pictures could reflect processing or lighting rather than different physical ink. Listings can be incomplete.

**Next step.** Read the release instructions, inspect literal size metadata, then freeze a small and justified source subset. Verify file bytes, image headers and page alignment before comparing ink. The aim is better evidence about ambiguous marks; this does not supply a decipherment key.
''',encoding='utf8')
dump(Path('results/E558/retention_validation.json'),dict(status='pass_scoped_f1r_file_metadata',P1=True,P2=o['P2'],processed_rows=4,raw_rows=38,f1r_metadata_candidates=42,no_native_pixels=True,no_file_format_band_or_calibration_admission=True))
extras=[s.as_posix() for s in Path('literature/raw/E558').rglob('*') if s.is_file()];print(dict(sealed=seal('E558',report,'E558 two f1r listings yield 42 metadata candidates (4 processed, 38 raw); P1/P2 pass only for filenames. Unchanged reader and independent association audit pass; no native pixels, band interpretation or file admission.',extras,'Exact TRAIN f1r source-file metadata candidates without payload access',bindings)))
