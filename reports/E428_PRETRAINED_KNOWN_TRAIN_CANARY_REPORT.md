# E428 — Established reader recognizes known TRAIN lines; implementation canary passes

K1–K4 PASS, K5 PASS_EXACT_REPLAY_AND_METRICS; joint implementation-canary readiness true. All32source/32white/32median cases retained, zero updates or decoder/parameter tuning. Whole original images processed by the qualified grayscale120/int-proportional Lanczos/white16padding route, no widthcap/cropping/exterior removal.

| Fixed comparison | Literal edit errors / target codepoints | CER | Exact lines | Valid empty outputs | Unreadable |
| --- | ---: | ---: | ---: | ---: | ---: |
| Source, paired labels |336/4,446|7.5574%|0/32|0/32|0|
| Same source outputs, offset7 mismatched labels |3,868/4,446|86.9996%|0/32|0/32|0|
| White whole-frame controls |0/0|notdefined|32/32|32/32|0|
| Lower-median whole-frame controls |0/0|notdefined|32/32|32/32|0|

The79.4422percentage-point paired/mismatched gap exceeds the frozen40point criterion. This is a fixed label-scoring derangement, not a separately trained mispaired network. No source line is perfect. NFD-only secondary comparison338/4,446=7.6023% error, no improvement or replacement of primary literal counts. Original labels/tokenization unchanged.

Alltargets strictly encodable;31timing-feasible/oneinfeasible (originalrow16) under both literal/NFD codec audits. This line remains in the all32primary score. No character or image was discarded to make a gate pass; allstrictdecoded outputs valid. Probability values/confidence are not proven calibrated, and correct-looking strings do not establish independent annotation truth or physical glyph boundaries.

Independent audit reconstructs all96inputtensors from exact original rawgeometry/pixels/constant-control definitions, replays all96full252class probability arrays exactly (maxdifference0), verifies greedy paths/strictcodec/timing/roles and recomputes allmetrics with a separate edit-distance implementation. Shared Pillow/codec libraries explicitly remain, not independent image-resampling or annotation systems. Producer endpoints were hash-bound after the independent auditor started, while it only read those files; this late binding is disclosed and verified after audit. Criteria/code were preregistered before inference; no claim output binding predates audit start. All102producerfiles unchanged.

Producer90.31seconds/guard105.42seconds/36,123,997bytes beforeaudit artifacts; auditguard84.97seconds/physical guards clean. Six metric/strict-error/timing fixtures pass. No GPUcomputation/modelupdates, newrows/Parquetdecode/manualviews/native/protectedvalues/Azure. Optional upstreamsoftwarewarnings retained. Exact raw source/model/runtime artifacts and previous failures preserved.

Observation: this established reader can extract substantial matching known text from these preserved TRAIN images and refuses the fixed background controls. Inference: a universal claim that these whole-source files are unusable for recognition is unsupported. This does not identify why the smaller readers collapsed: architecture, capacity, training amount/history, objective and preprocessing differ together. Black-exterior function/exact extraction-version binding remainUNKNOWN; do not reinterpret this as authorization for pixel repair.

Upstream training overlap is anticipated/UNKNOWN, same-dataset model; this is an implementation/source diagnostic, not fresh generalization, heldout evaluation or independent reading replication. Native47/28/26 protected boundaries stay closed, no Voynich units/key/language/sounds/meaning/decipherment. Next register a bounded error/timing/codec diagnostic using the completed fixed32 outputs, then select a discriminating control or physical-unit/source constraint investigation; retain noexactline result and all prior E405/E418blankfailures.

## Plain-language explanation

**Question.** Are the known medieval images usable by an established reader, even though our smaller models returned nothing?

**Approach.** We ran the unchanged pretrained reader on all32existing training images, tested blank versions, and compared the readings with both correct and deliberately mismatched labels.

**Findings.** It produced nonempty readings with about7.6character errors per100target characters. Mismatched labels scored much worse, and allblank controls stayed empty. Repeating the calculations gave exactly the same results.

**Limitations.** No whole line was perfect, one line has insufficient output timing for its target, and the model may already have trained on these pages. This does not explain the smaller models' failure or decipher Voynich.

**Next step.** Study the remaining errors and timing limitations using these fixed results, then design the next controlled test. No protected data will be opened on this result alone.
