from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/LR047_preregistration.json');verify_bindings(reg['bindings']);check_guard('LR047_DOCUMENTARY_RECEIPTS_INDEPENDENT');a=load('results/LR047/v1/independent_validation.json');assert a['status']=='pass';report='reports/LR047_KNOWN_LINE_PREPROCESSING_REVIEW.md';text='''# LR047 — General line-extraction documentation does not certify the selected dark exterior

D1 PARTIAL_DOCUMENTARY, D2 DOCUMENTED_GENERAL_PROXY_FILL, D3 UNKNOWN, D4 PASS. Three search queries/four opens/two finds, no local binary/data downloads/ordinary requests/graphic views. All four exact returned webtext objects retained with SHA256, source section and request ledger. No additional known-corpus/native/protected research rows opened. A documentary receipt check verifies counts/hashes/location markers; it does not automatically establish semantic or historical truth.

New primary findings are recorded once in the [68-word synthesis](../literature/notes/LR047_primary_synthesis.md), grounded in the [author-hosted paper's section3.1](https://malamatenia.github.io/pdfs/catmus.pdf), webtext page8/zero-based7/lines276–301. Only returned text and selected bibliography finds were consulted; the entire20-page PDF and graphics were not reviewed, PDFbinaryhash notacquired. Incidental unallocated teaching transcriptions and unrelated search snippets returned are documented, not used as corpus features or reading truth. No paper/data source silently replaced.

The current official [dataset file tree](https://huggingface.co/datasets/CATMuS/medieval/tree/main) displays short revision e119659, matching the prefix of our pinned acquisition revision. It does not identify the exporter implementation that produced our selected file. The medieval/src route returned an internal error, preserved. The separate segmentation dataset's src listing is not an exporter binding for the selected recognition dataset; no source-code implementation was consulted. Two open slots/one find slot remain unused when closing this bounded review.

E408's single primed graphic observation and E418's blank-collapse failure are unchanged. General extraction documentation cannot by itself justify calling any selected dark pixel an erroneous background, replacing it, changing source versions or interpreting glyphs. Exact row/file-to-processing-version binding, exterior function and contribution to reader failure stay UNKNOWN. No native unit/key/sound/language/meaning or causality claim. Original LR046/source-summary limits preserved; no repeated older card synthesis.

Next separately assess an established known-script reader's version/provenance/runtime readiness, with TRAIN overlap explicit and no native application. Alternatively a pixel-background counterfactual would require its own registered source-qualified rule, invalid/ink-touching controls and fixed evaluation; it would not be a correction to the raw source.

## Plain-language explanation

**Question.** Can documentation tell us whether the dark area around a line should be changed?

**Approach.** We checked primary documentation while preserving the exact downloaded images and earlier results.

**Findings.** The paper describes treating the area outside a text line differently from the writing. We have not linked that procedure to our exact file version.

**Limitations.** We still do not know what created this particular exterior or whether it caused the reader's failure. Changing it now would be a new experiment, not a verified repair.

**Next step.** Check the readiness of a proven reader on the same known TRAIN material. Keep raw images and uncertainty intact, and use any resulting evidence to choose a controlled diagnosis.
''';Path(report).write_text(text,encoding='utf8');dump(Path('results/LR047/retention_validation.json'),dict(status='pass',predictions=a['predictions'],requests=dict(queries=3,opens=4,finds=2),source_synthesis_words=68,source_quotes=0,all_source_derived_summary_words_conservative_upper_bound=180,exact_selected_row_version_binding_unknown=True,background_function_or_causation_not_established=True,all_four_returned_webtext_hashes_and_negative_route_retained=True,no_new_data_images_native_or_protected_values=True));bindings=dict(reg['bindings']);bindings.update({p.as_posix():sha(p) for p in Path('literature/raw').glob('LR047_web_call*.json')});note='LR047 preprocessingreview:D1partial/D2generalproxyfill documented/D3exactrowversionUNKNOWN/D4PASS.3queries/4opens/2finds/0downloadsviews, papersectiontext/sourcewebhashes/internalerrorretained. No blackexterior function/causality or pixelcorrection/nativeunits; next knownreader provenance/runtime readiness.';print(dict(status='sealed',paths=seal('LR047',report,note,['literature/notes/LR047_known_line_preprocessing_scope.md','literature/notes/LR047_primary_synthesis.md']+[p.as_posix() for p in Path('literature/raw').glob('LR047_web_call*.json')],'Primary known-line extraction documentation, exact source processing-version limitations and read-only receipts',bindings)))
