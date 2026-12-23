from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E434_preregistration.json');f=load('data/metadata/E434_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E434/v1/independent_static_audit.json');assert a['status']=='pass';check_guard('E434_STATIC_VIEWER');check_guard('E434_STATIC_VIEWER_AUDIT');source=Path('data/raw/E434_static_viewer/document.html').read_text(encoding='utf8');assert "const FOLIO = qs.get('folio') || 'f85v_86r';" in source and 'assets/folii/${FOLIO}/raw.jpg' in source and 'assets/folii/${FOLIO}/uv.jpg?v=5' in source
dump(Path('results/E434/v1/manual_template_reference_review.json'),dict(status='CANDIDATE_RESOURCE_PATH_ONLY',source_path='data/raw/E434_static_viewer/document.html',source_sha256=sha('data/raw/E434_static_viewer/document.html'),line_locators=dict(FOLIO=150,API=152,UV_asset=254,raw_asset=1034),selected_query_folio='f85v_86r',resolved_raw_asset_URL='https://voynich-sh.netlify.app/assets/folii/f85v_86r/raw.jpg',resolved_UV_style_asset_URL='https://voynich-sh.netlify.app/assets/folii/f85v_86r/uv.jpg?v=5',neither_image_requested=True,original_scan_and_crop_checksum_binding='UNKNOWN',resolution_is_our_static_template_substitution_not_browser_execution=True,semantic_gloss_and_dataset_API_not_requested=True))
report='reports/E434_STATIC_VIEWER_IMAGE_FRAME_DISCOVERY_REPORT.md';Path(report).write_text('''# E434 — Viewer names a raw-image candidate; scan provenance remains unknown

R1/R2/R4 PASS; R3 UNKNOWN_ORIGINAL_SCAN_CROP_BINDING. Three static requests acquired79,368bytes: documented HTML and the first two eligible same-origin JavaScript resources. No browser/JavaScript execution, image, corpus/table, API or gloss request. Six fixtures pass. HTML/resource URLs and exact checksums were frozen before script transfers; completed outputs bound before audit.

## Source-derived summary

The HTML selects a folio parameter and constructs raw and UV-style asset paths from it, with an API image route as another candidate. External script references concern site flags and authentication; the site flag declares read-only mode. The document's loading code references annotation and interpretation resources, but none were requested. These code statements describe a viewer workflow, not the exact dated annotation image or verified physical units.

[Preserved HTML](../data/raw/E434_static_viewer/document.html), source lines150–152/254/1022–1034; [site flag](../data/raw/E434_static_viewer/resource_0.js). Primary documented [viewer URL](https://voynich-sh.netlify.app/overlay.html?folio=f85v_86r). Source-derived summary remains below120words per source, zero quotations. URLs and resource names are metadata; static source may contain unlocated documentary examples, not parsed native features.

The qualified simple quote-fragment extractor returns no literal image paths because the relevant strings use backtick templates. A subsequent manual static-source review locates those templates and substitutes the already selected folio: raw candidate `https://voynich-sh.netlify.app/assets/folii/f85v_86r/raw.jpg`; processed candidate `https://voynich-sh.netlify.app/assets/folii/f85v_86r/uv.jpg?v=5`. This substitution is ours and not an executed viewer or proof of original scan identity. Both images remain unrequested. The template review is recorded separately from the original extraction outputs and their exact audit.

Independent audit reconstructs HTML tag references/DOM-order selection with a separate parser. Image-fragment extraction shares the declared regular-expression convention and is not a JavaScript semantic parser; no stronger independent literal-reading claim. The external Google script was rejected; only site_flags.js andauth.js acquired. No authentication, sign-in, account action, API mutation or permission bypass. Current-site bytes are preserved bySHA256 but not asserted to match the dated companion-dataset snapshot.

Observation: the selected viewer supplies a concrete raw-image candidate path for TRAIN groupf85_f86/fRos. Inference: a separately registered raw-image/polygon-frame plausibility check is possible without following gloss or mutation routes. UNKNOWN: original institution scan checksum/crop, correspondence to the dated annotations, physical sign boundaries and independent annotator agreement. Matching dimensions alone would not resolve them. E433's physicalNOT_READY and previous source failures remain unchanged.

Producer1.91seconds/guard5.05seconds; auditguard3.05seconds, no physical storage events. Allrawbytes/receipts/entrycode and earlier results preserved locally. No native corpus measurements, protected values, GPU/Azure/contact/publication/reset or decipherment. Next register exact candidate rawasset plus fixed source polygon metadata and a bounded source/frame view; preserve original pixels and all ambiguity.

## Plain-language explanation

**Question.** Which image does the annotation viewer use?

**Approach.** We downloaded only its static page and two code resources, without running the viewer or loading pictures.

**Findings.** The page names a raw-image path and a separate processed image path for the selected foldout. The raw path gives us a concrete candidate to check.

**Limitations.** We have not seen either picture or proved which original scan the raw file came from. Current viewer files may differ from the dated annotation package. A filename is not proof of a letter boundary or a reading.

**Next step.** Register a limited check of the raw candidate and coordinate frame, keeping proposed meanings and processed images out of the physical evidence.

[Protocol](../experiments/E434_STATIC_VIEWER_IMAGE_FRAME_DISCOVERY_PROTOCOL.md), [template review](../results/E434/v1/manual_template_reference_review.json), [retention audit](../results/E434/v1/independent_static_audit.json).
''',encoding='utf8')
dump(Path('results/E434/retention_validation.json'),dict(status='pass_with_original_frame_unknown',R1=a['R1'],R2=a['R2'],R3='UNKNOWN',R4=a['R4'],requests=3,bytes=79368,raw_asset_candidate_resolved_static_only=True,images_requested=0,external_code_executed=False,no_tables_corpus_API_or_glosses=True));extras=[q.as_posix() for q in Path('data/raw/E434_static_viewer').rglob('*') if q.is_file()]+['tests/test_E434_static_viewer_refs.py'];note='E434 staticviewer3requests79368bytes/sixfixtures/HTMLresourceauditPASS;R3scan/cropbindingUNKNOWN. Manualbacktick-template substitutionnamesTRAINfRosraw.jpgcandidate, no image/API/table/gloss request orbrowser/codeexecution. Exactsitebytes notdatedannotationframeproof. Next separatelyregisteredrawasset+polygonframe plausibility check withboundedviews, no meanings/units adoption.';print(dict(sealed=seal('E434',report,note,extras,'Static viewer resource provenance and candidate image path, original physical frame unresolved',bindings)))
