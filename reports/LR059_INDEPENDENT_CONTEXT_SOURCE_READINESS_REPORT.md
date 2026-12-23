# LR059 — Independent context source identified, not yet ready for scoring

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
