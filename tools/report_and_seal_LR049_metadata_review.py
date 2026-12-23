from pathlib import Path
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings
p=load('data/metadata/LR049_scope_registration.json');m=load('data/metadata/LR049_metadata_binding_v1.json');bindings={**p['bindings'],**m['bindings']};verify_bindings(bindings);o=Path('results/LR049');s=load(o/'metadata/selected_metadata.json');summary='''The selected repository advertises positioned tokens and manually traced gallows/baselines for the Rosettes foldout. Its documentation describes a 2412×2375 folio-image frame and paragraph-relative normalized tracing coordinates. It separates spatial annotations from speculative Latin glosses and describes editorial changes to community transcriptions. It declares CC BY4 for spatial data and a separate noncommercial font restriction. These are maintainer statements, not verified annotation accuracy or a decipherment. The exact reference-image crop, checksums and physical unit identities are not established here.''';assert len(summary.split())<=160
dump(o/'review.json',dict(status='PARTIAL_METADATA_READY_DOCUMENTATION_VERSION_UNBOUND',selected_source='https://github.com/alessandroplaca-uro/voynich-spatial-data',selected_commit=s['selected_commit'],tree_entries=78,source_summary=summary,source_summary_words=len(summary.split()),source_summary_budget=160,quotes=0,search_queries=2,source_opens=6,cached_finds=0,metadata_JSON_requests=2,failed_pinned_documentation_opens=5,coordinate_table_image_code_bodies_acquired=0,documentation_to_selected_commit_byte_binding='UNKNOWN',TRAIN_group='f85_f86',native_feature_or_protected_text_used=False,unlocated_documentary_examples_not_features=True,next_step='Separately register exact-version static documentation/source-frame qualification; no interpretation layer or images until physical/version/split constraints are frozen.'))
q=subprocess.run([sys.executable,'-X','utf8','tools/verify_LR049_metadata_review.py'],capture_output=True,text=True);(o/'audit.stdout.txt').write_text(q.stdout,encoding='utf8');(o/'audit.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0,q.stderr;report='reports/LR049_COORDINATE_ANNOTATION_METADATA_REPORT.md'
Path(report).write_text('''# LR049 — A TRAIN-compatible coordinate source, with unresolved version binding

Metadata acquisition and retained-artifact audit pass; physical-annotation readiness remains partial. Two initial registered searches selected the first primary creator result explicitly offering image-coordinate/transcription-linked annotations. No annotation table, manuscript image, interpretation file, font or external executable code was acquired or used.

## Source-derived summary

'''+summary+'''

[Maintainer repository documentation](https://github.com/alessandroplaca-uro/voynich-spatial-data), lines207–247 in the preserved web return. This source summary has '''+str(len(summary.split()))+''' words against the160-word budget, zero quotations. The web-rendered main-branch document is not byte-bound to the selected commit. Its statements remain attributed discovery leads.

## Provenance and readiness

Ordinary GitHub git-ref/tree metadata resolves commit `'''+s['selected_commit']+'''` and78tree entries, with advertised Git blob identifiers/sizes for README, VERSION and LICENSE. Metadata is not a downloaded or verified source-document body. The API-returned tree identifier is recorded exactly, not treated as an independently reconstructed Git object.

Five immutable-document web-reader opens fail with cache-miss returns: two GitHub blob routes, then three raw-content routes. All failures preserved, no version-page/license contents invented. Two searches/six source opens/two ordinary metadata JSON transfers exhaust the source-open/metadata caps; no corpus/image request. Two unused search slots do not authorize extending closed retrieval caps. Metadata worker0.63seconds/guard2.95seconds, no physical storage events.

Existing frozen split metadata puts the Rosettes physical group f85_f86, including fRos, in TRAIN. This establishes only eligibility for a future separately registered acquisition, not actual coordinate correctness, source pixel identity or permission to substitute an editorial witness. No native feature, glyph count or semantic anchor was computed. Search/documentation filenames and unlocated examples are documentary discovery; the speculative Latin interpretation layer was not consulted.

Observation: an advertised spatial annotation route exists for an eligible physical group. Inference: exact-version documentation and image-frame qualification are warranted before considering bounded source checks. UNKNOWN: matching documentation bytes at selectedcommit, actual reference-image/crop checksum, coordinate/pixel alignment, independent annotator agreement and historical glyph-unit truth. Maintainer claims cannot fill these gaps. Existing LR030/LR031 limitations remain unchanged and their closed budgets were not extended.

Next separately register a small exact-version static-source acquisition, compare advertised Git blob lengths/hashes, and inspect only documentation plus coordinate reconstruction/image-frame source. No table, image, semantic gloss or code execution in that stage. If the image-frame binding still fails, report NOT_READY rather than adopting the coordinates as physical truth. No decipherment, native language/key/sound, Azure/GPU/contact/publication or reset.

## Plain-language explanation

**Question.** Is there public data connecting Voynich writing to positions in its images?

**Approach.** We searched a small fixed set of leads and inspected repository documentation and file metadata, without opening the manuscript data or pictures.

**Findings.** One creator offers positioned writing and traced shapes for a foldout that belongs to our training set. The documentation keeps those observations separate from its speculative proposed meanings.

**Limitations.** We have not checked the actual traces or pictures. Attempts to read the fixed-version documentation failed, so its exact version and image correspondence remain unresolved. Finding annotations does not mean they are correct or that the manuscript is deciphered.

**Next step.** Verify the exact documentation and coordinate frame before any limited training-image inspection. Keep the proposed Latin meanings out of the evidence.

[Frozen scope](../literature/notes/LR049_coordinate_annotation_availability_scope.md), [selection record](../results/LR049/selection_before_open.json), [review](../results/LR049/review.json), [retention audit](../results/LR049/independent_retention_audit.json).
''',encoding='utf8')
dump(o/'retention_validation.json',dict(status='pass_with_documentation_version_gap',selected_commit=s['selected_commit'],metadata_ready=True,physical_annotation_ready=False,pinned_documentation_failures=5,TRAIN_group_eligibility_metadata_only=True,no_native_features_tables_images_or_interpretation_adoption=True))
bindings['data/metadata/folio_split.json']=sha('data/metadata/folio_split.json');note='LR049 coordinateannotation metadata: selectedPlacaRosettesrepo/commit'+s['selected_commit']+'/78treeentries;TRAINf85_f86eligiblemetadataonly.2queries/6opens/2JSONGETs/5pinned-doccachemisses preserved;doc-to-commit bytebindingUNKNOWN/no table/image/gloss/codebody/nativefeatures. Next separatelyregistered exactstaticdoc/frame acquisition withGitblob checks beforephysicalannotationuse.';print(dict(sealed=seal('LR049',report,note,[],'Bounded primary-source annotation metadata review with exact source-version/image-frame uncertainty',bindings)))
