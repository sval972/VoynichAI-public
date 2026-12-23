from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E433_preregistration.json');f=load('data/metadata/E433_completed_acquisition_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E433/v1/independent_acquisition_audit.json');assert a['status']=='pass';g=check_guard('E433_ANNOTATION_DOCS');check_guard('E433_ANNOTATION_DOCS_AUDIT');raw=Path('data/raw/E433_annotation_docs');summaries={
'README.md':'Pinned documentation is now acquired exactly. It distinguishes annotated placements from interpretation and describes manual refinement. The image-coordinate frame is documented, but no checksum-bound original scan or crop is supplied by the selected files.',
'VERSION.json':'The version file names dataset version2026-07-18b, an upstream data branch and abbreviated source commit334b73340. These labels are documentary; this stage does not resolve that separate upstream commit or recompute its reported counts.',
'LICENSE':'The license declares CC BY4 for spatial data, tracings and annotations, attributes the community transliteration sources and editorial changes, and states that manuscript images are not included. It does not independently establish every underlying source right.',
'scripts/rebuild_overlay_defaults.py':'The static reconstruction source uses39pixel padding and3600normalized crop width, with an empirical mean-radius scale for rings when at least six vectors exist. It derives centers and angles from supplied baseline endpoints, rounds outputs and estimates display font size from vector length and token length. Its header says manual refinement follows these defaults. No source image URL, file digest or certified glyph boundaries appear in this selected script.',
'scripts/gen_uv_plate.py':'The selected recipe reads an input scan, constructs a grayscale background-subtracted normalized and sharpened rendering, then writes a JPEG. It is a UV-style presentation recipe; it does not establish a physical ultraviolet acquisition or identify the original source scan.'}
for name,summary in summaries.items():assert len(summary.split())<=(50 if name=='README.md' else 120)
dump(Path('results/E433/v1/static_source_review.json'),dict(status='EXACT_DOCUMENTATION_FRAME_PROVENANCE_UNKNOWN',G3='UNKNOWN_ORIGINAL_IMAGE_AND_PHYSICAL_UNIT_BINDING',source_summaries={name:dict(summary=text,words=len(text.split()),budget=50 if name=='README.md' else 120,quotes=0,sha256=sha(raw/name)) for name,text in summaries.items()},source_frame_URL_checksum_crop_binding='UNKNOWN',upstream_short_commit_not_resolved=True,no_external_code_executed=True,no_physical_UV_acquisition_claim=True,manual_refinement_not_independent_paleography=True,coordinate_tables_images_corpus_or_glosses_acquired=False))
report='reports/E433_PINNED_ANNOTATION_DOCUMENTATION_REPORT.md';text='''# E433 — Exact annotation documentation acquired; original-image binding unresolved

G1/G2/G4 PASS, G3 UNKNOWN_ORIGINAL_IMAGE_AND_PHYSICAL_UNIT_BINDING. All five selected files at commit7580dafa624cf23a63665f4819022003f8d128ef match their advertised byte lengths and Git blob SHA1 identifiers; SHA256 raw copies preserved. Five ordinary requests,11,987bytes, no redirects or fallback version. Six scientific fixtures pass. The independent audit recomputes the Git object header/hashes and static AST counts without the production blob helper or executing either downloaded script.

## Source-derived summaries

'''
for name,summary in summaries.items():text+='**'+name+'.** '+summary+'\n\n'
text+='''Exact source locators: [README](../data/raw/E433_annotation_docs/README.md), [version](../data/raw/E433_annotation_docs/VERSION.json), [license](../data/raw/E433_annotation_docs/LICENSE), [placement source](../data/raw/E433_annotation_docs/scripts/rebuild_overlay_defaults.py), [rendering source](../data/raw/E433_annotation_docs/scripts/gen_uv_plate.py). [Primary fixed-version repository](https://github.com/alessandroplaca-uro/voynich-spatial-data/tree/7580dafa624cf23a63665f4819022003f8d128ef). Each document has a recorded word budget, zero quotations and exact byte provenance in the static review.

## Research consequence

Observation: the exact source-code/documentation route is qualified, whereas the selected files do not provide a checksum-bound original image and crop. Their computational defaults and manually adjusted placements are different provenance stages. Inference: a rebuilt label location cannot be treated as a certified character boundary or an independently measured source pixel. The code's UV-style rendering is not independent evidence of physical UV acquisition; this does not rule out other real scans elsewhere in the author's workflow.

The advertised upstream branch/version is distinct from the companion-repository commit; an abbreviated identifier cannot silently replace an immutable source version. No reconstructed placements, token counts, corpus features or font-based glyph evidence were computed. Source-defined token length in display sizing is supplied transcription, not newly discovered intrinsic unit count. Native groupf85_f86/fRos remains TRAIN by existing metadata, but no new native text/image values were used here. No interpretation layer or Latin gloss consulted.

Next separately register source-frame discovery from explicitly referenced public metadata or a declared coordinate-only qualification. Prefer identifying the exact scan/crop before any physical trace check. If it remains unknown, preserve NOT_READY for pixel correspondence rather than choose a visually convenient scale or annotation as truth. LR049's failed immutable-document web opens remain unchanged; this ordinary exact-byte acquisition is a new bounded experiment, not retrospective replacement of that review.

Producer and independent-audit guards3.08/2.98seconds, no physical storage events. All raw versions, source hashes, transfer receipts and earlier results retained; downloaded code parsed statically only. No image, coordinate table, full corpus, font, protected values, GPU/Azure/contact/publication/reset. No decipherment, native language/key/sound/meaning or annotation truth established.

## Plain-language explanation

**Question.** Can we verify the exact files behind the newly found coordinate annotations?

**Approach.** We downloaded only five fixed-version documentation and processing files, checked their exact hashes, and read the code without running it.

**Findings.** The files match the advertised version. The placement process uses supplied traces, some fitted geometry and later manual adjustment. The supplied UV-style recipe produces an enhanced rendering from an input image.

**Limitations.** These files do not identify the exact original scan and crop by checksum, and they do not certify that the traced shapes are separate letters. An enhanced rendering is not automatically an independent photograph. No Voynich text was translated.

**Next step.** Find the original image-frame identity before comparing traces with pixels. Keep the proposed meanings separate from the spatial observations.

[Protocol](../experiments/E433_PINNED_ANNOTATION_DOCUMENTATION_PROTOCOL.md), [source review](../results/E433/v1/static_source_review.json), [byte/AST audit](../results/E433/v1/independent_acquisition_audit.json).
''';Path(report).write_text(text,encoding='utf8');dump(Path('results/E433/retention_validation.json'),dict(status='pass_with_physical_frame_unknown',G1=a['G1'],G2=a['G2'],G3='UNKNOWN',G4=a['G4'],exact_source_files=5,total_bytes=11987,selected_commit=p['selected_commit'],physical_annotation_ready=False,external_code_executed=False,no_images_tables_corpus_or_glosses=True))
extras=[q.as_posix() for q in raw.rglob('*') if q.is_file()]+['tests/test_E433_git_blob.py'];note='E433 exact5annotationdocs/sourcefiles11987bytes/Gitblob+SHA256match/sixfixtures/staticASTauditPASS;G3originalimage/crop/physicalunitbindingUNKNOWN. Reconstructiondefaults empiricalrings/manualrefinements;UV-style recipe notphysicalUVproof. No corpus/tables/images/glosses/codeexecution. Next separatelyregistered exactsourceframe discovery, retainphysicalNOT_READY.';print(dict(sealed=seal('E433',report,note,extras,'Exact-version static annotation documentation/source qualification, physical image-frame unresolved',bindings)))
