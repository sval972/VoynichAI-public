# E1172 — Word-onset register fails matched memory and unfamiliar-word tests

31 October2026 cycle17block6. ANCHOR_CRITERION_NOT_MET; independent feature,
fit-table, exact categorical probability and group-bootstrap audit PASS.

## Plain-language account

**Question.** When predicting a later character inside a written word, is its
first character a useful special memory, beyond recent characters and position?
**Approach.** Compare local memory, memory of the initial character and memory
of one extra recent character. Give all models the same word-length, position
and line-role information, fit only other TRAIN groups, and require gains both
overall and on spellings absent from fitting data. **Finding.** The onset rule
does not earn the criterion. It loses to the recent-memory control overall in
both transcriptions. On unfamiliar spellings it worsens the local predictor,
with wholly negative resampling ranges in both. **Why it matters.** A positive
overall local-baseline gain cannot establish a productive word-onset mechanism;
the matched memory and unfamiliar-word controls change the interpretation.
**Limitations.** One fixed estimator, sparse contexts, adaptive TRAIN, related
transcriptions and supplied lengths/roles. Failure does not prove absence of
long-range structure or reject language. No whole-word probability, physical
word certification, translation or certified intermediate breakthrough.
**Next step.** Close the anchor/position/memory/mask grid without another initial
substring, distance, smoother or favored subset. Review the cycle, then assess
a genuinely different prediction about ordered two-word phrase recurrence under
the already qualified line-local composition reference. First check completed
recurrence/ordering studies and preserve their exact endpoints/scopes.

## Fixed comparison

[Protocol](../experiments/E1172_WITHIN_WORD_ANCHOR_PROTOCOL.md), packet5875a34d72.
Only fifth-and-later glyph events. LOCAL knows lasttwo plus word role, capped
absolute position and remaining length. ONSET adds the first glyph; RECENT adds
the third-previous glyph, a different location at every evaluated event.
Both have25possible register values, shared hierarchy/backoff20, with actual
context counts unequal and reported. Models receive length/role; event products
are not claimed as normalized whole-word generation probabilities.

ALL and exact unfamiliar complete-word masks were frozen before source access.
Require ONSEToverLOCAL>=.01bits/event and ONSEToverRECENT>=.005, each lower>0,
both masks/both views. Eight criteria, only ZL ALLoverLOCAL passes.

|View/mask|ONSET−LOCAL bits/event|Fixed95% range|ONSET−RECENT|Fixed95% range|
|---|---:|---|---:|---|
|ZL ALL|0.015924352|[0.010995099,0.020545751]|−0.009469452|[−0.014930120,−0.001768018]|
|ZL NOVEL|−0.023280927|[−0.029100831,−0.016421831]|−0.008559845|[−0.019774068,0.007698612]|
|IT ALL|0.008942190|[0.002925816,0.014692533]|−0.003573665|[−0.006964225,−0.000228306]|
|IT NOVEL|−0.035732155|[−0.043256738,−0.027687423]|0.001829314|[−0.005083294,0.009861383]|

IT's overall local gain is positive with positive range but below.01. Its novel
recent-control point is positive but below.005 and uncertain. None rescues the
conjunction. These are conditional predictions, not population confidence
intervals or historical model odds. Familiarity/selection and estimator sparsity
can affect the difference; no causal attribution of the gain to memorization.

All8115ZL events/43groups and19034IT/45groups pass support; NOVEL3578ZL/43groups
and7239IT/45groups. All2257lines/19933words remain in identity/disposition records,
including short words that have no target. No word or original physical group
was dropped for a negative gain. Ten otherfold fits include complete fitting
word-type lists for exact novelty. Same2000physical-group draws/view are reused
across both masks/contrasts, with denominators recomputed and allindices retained.

Actual fitted context rows / nonzero target-count cells across five folds:

|Model|ZL rows/cells range|IT rows/cells range|
|---|---|---|
|P|27 /274–296|27 /329–346|
|M1|305–331 /690–845|359–377 /1072–1273|
|LOCAL|826–1004 /1237–1581|1278–1489 /2190–2721|
|ONSET|1713–2193 /2097–2780|3047–3872 /3960–5270|
|RECENT|1431–1816 /1813–2410|2482–3090 /3436–4488|

The added registers have matched nominal domains, not identical fitted capacity.
Short-word counts are1738/5682ZL and4838/14251IT, all retained without targets.

## Verification, preparation corrections and source limits

Six focused checks pass: event offsets/roles/novelty; positive normalized rows
and unseen backoff; onset-only/recent-only controls; fold/novel identity isolation;
support/weighted bootstrap/conjunction; source/group/duplicate/target-not-feature
and zero-denominator refusals. Independent regex/prefix event extraction,
flattened Counters and rational iterative hierarchy match every native event,
fitting table, target probability, novelty flag, group/draw and comparison.
Shared source, alphabet, PRNG and log primitive remain explicit limitations.

Initial invented-test expectations were wrong: three six-character words have
six late events, not four; a nonempty constant-register child row need not equal
its parent because it adds an empirical shrinkage layer. Original tests and
correction record preserved. Only those expectations changed before timing,
freeze or data; models/protocol/criteria unchanged. Full-size invented2257lines/
19933words/88groups/10fits/score/bootstrap replay passed before native.

Producer7.914s/auditor7.534s, hard300s/128MiB. Four new E1165fullTRAIN frame
passes consumed/closed0, no closure third source hash. Only original identity,
line,K/glyph-count fields used; predecessor/oldsourcebindings not followed.
Known-SHA history UNKNOWN/manual closures reconciled, not pristine evidence.
One preprotocol TRAIN-only E1151parameter-container read checked alphabet; the
existing E005literal alphabet sufficed, and native read no such bundle or old
teacher/model profile. No raw E007/E030, protected VAL/FINAL/providerTEST, STA,
image, external retrieval, cloud or researcher contact. No old E1107/E1118/
E1138/E1165/E1169result, original partial or closed scope is repaired.

This exact conditional target/model/role/position/register/mask/gate/margin
grid is CLOSED. No additional memory distance, prefix substring, target position,
alphabet, smoothing, novelty definition or weighting rescue. Continuous research
continues; a negative study is a constraint, not a decipherment or quota stop.
