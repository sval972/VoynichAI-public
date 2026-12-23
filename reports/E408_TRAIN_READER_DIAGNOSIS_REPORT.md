# E408 — TRAIN-only diagnosis of blank predictions

D1 PASS, D2/D3 SUPPORTED, D4 SUPPORTED_PRIMED_SINGLE_FRAME_INSPECTION. Independent audit verifies all384 emission-statistic cases,64 endpoint source CTC gradients,32 geometry cases and one exact source-pixel copy. Maximum scalar difference3.11e-15. Every source endpoint frame has blank as its most probable class; average blank probability per line/model ranges0.78433–0.84535. Greedy collapse is therefore frame-level blank dominance, rather than repeated nonblank classes collapsed away.

Source-versus-white maximum absolute logit differences range6.38016–6.78016 across both arms/all32 lines. Positive-source per-target logit-gradient norms range0.00797–0.05182 and remain nonzero. These finite diagnostics support surviving image dependence and an unminimized source objective; they do not isolate the cause of failed recognition or imply correct character alignment. Qualified NumPy CTC is unchanged; gradient reference reused/recomputed, not a second independent gradient algorithm.

Full-frame height32 widths provide1.89908–5.90588 horizontal pixels per raw target codepoint. Combining signs, spaces, variable glyph widths and irregular baselines prevent interpreting this ratio as physical letter width or proof of unreadability. New finer temporal positions remain feasible for all32, while E402 row16 old temporal failure is preserved. No resizing or fitting was changed here.

Exactly the fixed first nominal TRAIN row2 was viewed once as a whole image:4814×173RGB pixels, sourcebinarySHA2568b1726f50c2a7e6e6320b21b742743592e9fa40546f580ae711666d725d83421. Its unmodified PNG copy roundtrips every decoded pixel. One long horizontal writing band, irregular boundaries and solid black exterior regions are visible. The black exterior may be region-mask background, but its function is undocumented here. Existing1-grayscale/255 maps both black writing and black exterior to high values. This is a testable preprocessing concern, not proof of causation. No independent transcription, glyph/line alignment or new source row was selected. The supplied text was already exposed in E402, so this inspection is explicitly primed. No other source or derived image was manually viewed.

Five scientific fixtures pass; producer/auditor guards6.92/6.84s, clean physical events. No new fitting, source download, codec pass, native exposure, held-out values, GPU training or Azure. All outputs/sourcebindings/uncertainty retained. Registration included then-current mutable strategy files; exact copies and a supplemental resolution receipt preserve their frozen context before completion changes live indices. Original registration/code stay unchanged; future context checks must use these archives.

## Plain-language explanation

**Question.** Why does the trained reader return nothing, and what can we learn before trying another model?

**Approach.** We inspected its saved probabilities and learning signals on the same training lines. We also looked at one previously fixed source image and checked the amount of detail retained by resizing.

**Findings.** The reader favors the blank symbol at every position. It does respond differently to real images and blank backgrounds, and its learning signal has not vanished. The source image includes black exterior areas that the current preprocessing treats like dark writing; resizing also leaves only a few horizontal pixels per text codepoint.

**Limitations.** These clues do not establish why training failed. One viewed image cannot represent every line, and knowing its supplied text makes this a primed inspection. We have not changed the model or tested unseen text.

**Next step.** Separately test border handling, resolution and learning behavior with controlled TRAIN examples before any new long run. Continue native-text code-unit research with preserved controls and explicit search limits.
