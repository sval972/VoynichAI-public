from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/LR059_preregistration.json');verify_bindings(p['bindings']);o=Path('results/LR059');o.mkdir(parents=True,exist_ok=False)
records=[
 dict(name='DCS original homepage',url='https://sanskrit-linguistics.org/dcs/index.php',tool_reference='turn390view0',excerpt='The Digital Corpus of Sanskrit (DCS) is a Sandhi-split corpus of Sanskrit texts with full morphological and lexical analysis.',observations=['Creator source links annotations for download','Segmentation and analysis are corpus representations, not our frozen UDHR orthographic word view'],ready_for_prior=False),
 dict(name='Original creator repository',url='https://github.com/OliverHellwig/sanskrit',tool_reference='turn390view1',excerpt='Data for the quantitative study of (Vedic) Sanskrit',observations=['Original owner OliverHellwig','Repository contains dcs/data; no exact commit or corpus file admitted here'],ready_for_prior=False),
 dict(name='CLTK derivative repository',url='https://github.com/cltk/sanskrit_text_dcs',tool_reference='turn390view2',excerpt='Sanskrit Corpus from DCS',observations=['Derivative describes lemmatized DCS origin','Exact text schema/rights/version not checked; not an independent DCS witness'],ready_for_prior=False),
 dict(name='Author ByT5-Sanskrit paper metadata',url='https://arxiv.org/abs/2409.13920',tool_reference='turn390view3',excerpt='One Model is All You Need: ByT5-Sanskrit, a Unified Model for Sanskrit NLP Tasks',observations=['Nehrdich/Hellwig/Keutzer, v1 submitted20September2024','Abstract describes segmentation and linguistic annotation applications, not a calibrated generative probability prior for these decoding candidates','Full paper/model card/weights/overlap/license/resource requirements not inspected'],ready_for_prior=False),
 dict(name='DCS original copyright page',url='https://sanskrit-linguistics.org/dcs/index.php?contents=impressum',tool_reference='turn391view0',excerpt='Creative Commons Attribution 3.0 Unported License',observations=['Website creator/maintainer OliverHellwig','Website grants quoted license; distinct scope from repository data terms'],ready_for_prior=False),
 dict(name='Original dcs/data documentation',url='https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data',tool_reference='turn391view1',excerpt='Creative Common BY 4.0 (CC BY 4.0) license.',observations=['Explicit data and child-directory CC BY4.0 terms','conllu directory linked; README also describes a November2018 database dump','Pinned commit/file/schema/script/surface representation and source-overlap audit pending'],ready_for_prior=False)]
raw=[]
for i,r in enumerate(records):
 path=Path('literature/raw')/f'LR059_metadata_excerpt_{i}.txt';assert not path.exists();path.write_text(r['excerpt']+'\n',encoding='utf8');r.update(excerpt_path=path.as_posix(),excerpt_sha256=sha(path),excerpt_is_exact_selected_tool_text_not_raw_HTTP=True);raw.append(path.as_posix())
dump(o/'primary_metadata_records.json',dict(read_utc=datetime.now(timezone.utc).isoformat(),records=records,preliminary_queries=2,post_registration_metadata_pages=6,corpus_downloads=0,model_downloads=0,corpus_text_feature_exposure=0,source_independence_from_UDHR_not_established=True,no_native_data_or_language_claim=True))
report='reports/LR059_INDEPENDENT_CONTEXT_SOURCE_READINESS_REPORT.md';Path(report).write_text('''# LR059 — Independent context source identified, not yet ready for scoring

The original Digital Corpus of Sanskrit provides a concrete route for an independent known-language context control. Its own description is sandhi-split and morphologically/lexically annotated; that representation cannot be silently treated as the existing modernUDHRorthographic word stream. Original data documentation links a conllu directory, but exact commit, files, field schema, script, source-overlap and sample-role split remain unverified. [DCS homepage](https://sanskrit-linguistics.org/dcs/index.php), [original data documentation](https://github.com/OliverHellwig/sanskrit/tree/master/dcs/data).

Source terms differ in stated scope: the original website identifies CC BY3.0Unported, while the creator's repository explicitly labels data/child directories CC BY4.0. Both records preserved; no blanket license assumption or corpus redistribution. The root repository and CLTK derivative establish routes, not independent samples or validated raw context. The derivative describes lemmatized origin and is not admitted. [Website terms](https://sanskrit-linguistics.org/dcs/index.php?contents=impressum), [creator repository](https://github.com/OliverHellwig/sanskrit), [CLTK repository](https://github.com/cltk/sanskrit_text_dcs).

The author ByT5-Sanskrit abstract describes segmentation and linguistic annotation. We have not inspected its full methods, model card, weights, overlap, probability interpretation or resource requirements, so it is not adopted as a generative context scorer. A task model's title/performance claims do not certify this use. [Author paper metadata](https://arxiv.org/abs/2409.13920).

Two preliminary searches disclosed before registration; six bounded post-registration metadata pages. Six short exact selected tool-text excerpts/URLs/checksums retained, not full rawHTTP/page snapshots. No corpus/model downloads, corpus feature extraction, native/protected text/image values, fitting, GPU/Azure, contact or publication. Known-language control only: Sanskrit selected because the completed known ambiguity occurs there, not as a Voynich-language hypothesis. The source is a lead, not a qualified prior or independent evaluation.

Next separately freeze a pinned creator-repository metadata/schema acquisition, preserve source terms and document identity/representations, then allocate TRAIN/VAL/FINAL roles before corpus inspection. Compare literal surface context with the unchanged known control under an explicitly qualified conversion, or refuse if correspondence cannot be justified. Begin with localCPUcounted priors and negative controls; no expensive model or cloud requirement established. Retrospective control selection and genre/time mismatch remain limitations.

## Plain-language explanation

**Question.** Could independent context help distinguish the wrong dictionary-compatible readings in our known-text test?

**Approach.** We checked the original corpus creator's documentation and an author model description, without downloading or scoring texts.

**Findings.** There is a promising corpus route, but its words are represented differently and the exact files still need checking.

**Limitations.** We do not yet have a usable context model or verified independence from the control text. This is not evidence that Voynich is Sanskrit.

**Next step.** Pin the source version, check its structure and overlap, then test a small context scorer on known examples with deliberately wrong alternatives.
''',encoding='utf8')
dump(o/'retention_validation.json',dict(status='primary_context_metadata_lead_not_prior_ready',metadata_pages=6,downloads=0,corpus_model_not_adopted=True,known_language_control_only=True))
print(dict(sealed=seal('LR059',report,'LR059 original DCS context-data route/website3.0vsdata4.0terms documented;6metadata pages,0downloads. Exactschema/version/overlap/prior readiness pending, no native language claim.',raw,'Bounded primary metadata source readiness for independent known-language context control',p['bindings'])))
