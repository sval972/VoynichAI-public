_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# What local boundary prediction and conditional references establish in Voynich transcriptions

Internal methods manuscript, v0.2 — 2026-10-16. Retrospective synthesis of
completed E103–E110 and E709–E713 results and version-pinned source review.
Not submitted or peer reviewed; no decipherment or novelty claim. Human
authorship/contribution and publication readiness remain unresolved. Version0.1
is preserved unchanged.

## Abstract

Neighboring token-endpoint dependence is longstanding Voynich evidence, but
its interpretation depends on the reference and prediction task. We retain
previous conditional-prediction, signed-loss and restricted-generator results,
then separate coarse positional classes from fine symbol identity using
whole-word conditional references. In the fixed strict training views, a
large END/START meeting rate is close to its same-inventory expectation;
keeping line-edge words fixed leaves 0.18–0.41
percentage points of excess. Fine endpoint information nevertheless exceeds
the complete-word reference mean by 0.171–0.196
bits per boundary, with much of the excess within fixed coarse classes.
This survives the stronger fixed-edge reference. Exact moment controls,
independent draw replay and a four-term information identity make these
measurements auditable. A pinned implementation review also shows why
tokenizer fallbacks, operational gates and source editions need explicit
qualification. All findings are development diagnostics: they constrain
specified models and references without identifying language, historical
production, sounds or meanings.

## Plain-language explanation

**Question.** Do the manuscript's neighboring word shapes follow rules, and
which of those rules might help us evaluate an eventual reading?

**Approach.** We keep earlier prediction experiments and add comparisons
that rearrange complete words inside each original line. A second comparison
keeps the first and last words in place. We distinguish broad beginning/ending
categories from the identities of particular written symbols.

**Findings.** The broad pattern is largely expected from the words available
and where line endpoints sit. The finer symbol-to-symbol relationship remains
much stronger in the original order. Earlier predictors also benefit from a
particular immediate-neighbor clue, while the fixed copying examples tested
do not reproduce that benefit. These are different measurements, not multiple
independent confirmations of a language.

**Limits.** A rule can be produced by spelling, notation, copying, layout or
meaningful language. We still cannot assign any native word a verified meaning.
The same training pages have informed earlier choices. Neither a good score,
many software checks nor a familiar-looking plant supplies a translation.

**Next step.** Keep these diagnostics fixed for explicit future proposals.
Prioritize independently supported physical writing and word-to-object evidence,
with alternatives retained, and require a fixed reading to predict material
not used to propose it. This draft records constraints and limits; it is not
a decipherment announcement or a submission-ready publication.

## 1. Research position and prior work

Currier's seminar papers described ending-to-next-initial restrictions, especially in Biological B. Reddy and Knight compared cross-validated prediction of initial characters from preceding endings. Smith and Ponzi studied glyph combinations across spaces in different transcriptions and varieties, highlighting y/q and a mismatch for an earlier generated sample. Bowern and Lindemann discuss y before qo and possible grammatical readings. Rozanova and Temerev emphasize local edge information and the difficulty of reproducing it with concrete controls. We claim none of these broad observations as a new discovery [1–5].

Our candidate contribution is a reproducible separation of predictive endpoints, conditional references, loss contributions and restricted-model comparisons. The [E109 audit](../../../reports/E109_BOUNDARY_LITERATURE_REPORT.md) gives page anchors and version qualifications. Timm and Schinner's full article remained unavailable through inspected routes [6]; retained implementation evidence must not be described as complete article replication. The 2026 Python port includes the previous-dy prefix preference, but its calibration and layout template differ from our pinned original-Java trajectories. Their controls are not interchangeable.

## 2. Data and exposure

IT and ZL are distinct transcription witnesses; EVA and STA are distinct unit representations. These four configurations are not four independent manuscripts. Eligible native windows come only from the project's training partition. The physical-group split remains 47 training, 28 validation and 26 test groups; strict eligible subsets differ by witness. Validation and test text were not computationally evaluated here. Public-paper examples and aggregate claims were separately logged as discovery exposure.

Native development uses five source-group folds with 16 deterministic draws per fold. These folds have been reused extensively; feature selection is adaptive. Observations across draws overlap and must not be treated as independent replication. The broader controls use 22 fitting Pliny books and 196 fitting Culpeper entries, preserving their own source groups and explicit normalization. They are edited printed sources, not medieval manuscript controls. English is an expanded nineteenth-century edition. Punctuation removal, apostrophe treatment, ineligible runs and segmentation are inherited unchanged from E087/E103.

The new inventory/reference analyses use all strict eligible TRAIN lines
from unchanged E030 records. For each witness, the native cohort and its frozen
witness-matched cohort are separate; EVA and canonical STA remain separate.
The 8 configurations overlap. Strict policies omit uncertain
or ineligible lines rather than repairing words. Per-word STA code lists retain
their existing source spans; the two characters in a serialized unit identifier
are not treated as separate historical signs. The extra analyses neither open
native validation/test text nor validate the historical units or boundaries.

## 3. Predictors and endpoints

Let t be the next initial unit and x the preceding terminal unit. Context c contains capped adjacent-word lengths and the boundary's position in a four-word window. U is the smoothed unconditional initial-unit distribution. CTX backs a c-specific distribution toward U with strength 20; EDGE additionally conditions on x and backs toward CTX with the same strength. The fitting vocabulary is fixed from training; unseen evaluation outcomes are represented by UNK. All displayed results include those outcomes (ALL). Previously sealed KNOWN-only sensitivity results preserve the main directions but answer a restricted question.

The loss of an observed outcome is -log2 P(t). A reported X - Y gain means loss(X) minus loss(Y), so positive values favor Y. Finite fitted gain is neither population mutual information nor a translation score. Richer predictors may lose because their conditional cells are sparse.

For the compact QY model let q denote the registered q-initial event and b indicate the registered preceding y-ending event. Fit r=P(q|b,c) with CTX backoff. Then QY(q)=r and, for t other than q, QY(t)=(1-r)CTX(t)/(1-CTX(q)). The probabilities sum to one and preserve the baseline relative probabilities within the non-q outcomes. If q is absent from fitting vocabulary the model falls back to CTX; UNK is never silently substituted for q. YEND instead models all initial outcomes conditional on b. These are fixed event predicates, not phonetic or causal mappings.

For distance comparisons, A uses the immediately previous y-ending event, R the second previous event and AR both flags. Every model predicts exactly the same targets at the final two positions of each window. Remote-word length is not added as a separate control. Joint-model losses can reflect sparse cells, so failure of AR to help does not prove conditional independence.

### Complete-word reference definitions

For each configuration, START means a unit's word-initial count is strictly
greater than twice its word-final count; END is the reverse; other units are
NEUTRAL. Exact equalities remain neutral. Classes are fitted only on the fixed
TRAIN inventory and are invariant under both references. A word has binary
flags a for an END final and b for a START initial. The scalar score is the
sum of a(left)×b(right) across within-line adjacencies.

FREE uniformly permutes complete word occurrences within each original line.
FIXED_EDGE permutes only interior occurrences, leaving endpoint words fixed.
Duplicate words remain occurrences. Nothing joins separate lines or removes
interior words. E711 gives exact rational means and variances for the scalar
score; independent line-reference means/variances sum. Cantelli bounds are
conditional reference bounds, not language probabilities or population tests.

Fine information uses every actual endpoint-pair count and the same fixed
classes. For each configuration/reference, E713 uses the frozen independent
seeds and source order; every reference draw retains its complete sparse count
table and word-occurrence order hash. The information of an exact expected
count table differs from mean information across finite shuffled tables. We
retain both and never use the former as a substitute finite-sample correction.

## 4. Results

### 4.1 Raw prediction and conditional references answer different questions

E103 found negative average EDGE gains in both broader controls. E104 retained only repetition zero and shuffled target outcomes within exact c strata, separately in fit and evaluation, preserving the baseline counts while refitting EDGE. There are 99 references; the displayed conservative rank includes the observed configuration and ties. The 960 evaluation observations per source pool five fold-specific draws, not the full repetition set. These are finite conditional comparisons, not new independent p-values or generated coherent documents.

| Source | Actual gain | Reference mean | Rank numerator | Denominator |
|---|---|---|---|---|
| IT_EVA | 0.129462 | -0.047459 | 1 | 100 |
| IT_STA | 0.066656 | -0.062579 | 1 | 100 |
| ZL_EVA | 0.104924 | -0.049531 | 1 | 100 |
| ZL_STA | 0.073029 | -0.059764 | 1 | 100 |
| LA | -0.097707 | -0.119453 | 18 | 100 |
| EN | -0.066455 | -0.118736 | 1 | 100 |

English illustrates the distinction: its raw gain is negative, yet it ranks ahead of its conditional references. Latin does not achieve the same extreme rank. Individual fold results vary. Subtracting a reference mean is a diagnostic contrast, not an unbiased correction for information or a proof of language specificity.

### 4.2 Positive and negative contributions cancel

E105 pools all 80 native development draws, with 15,360 scored boundary occurrences per configuration. Positive and negative sums divided by the same denominator exactly conserve the net gain. These are contributions of observations under a fixed fitted model, not effects of removing a rule.

| Configuration | Positive contribution | Negative contribution | Net gain |
|---|---|---|---|
| IT_EVA | 0.281214 | -0.180545 | 0.100670 |
| IT_STA | 0.248122 | -0.195773 | 0.052349 |
| ZL_EVA | 0.282754 | -0.185850 | 0.096903 |
| ZL_STA | 0.258435 | -0.199204 | 0.059232 |

The y/q pair is prominent in both representations, but some cells lose. Dividing a prominent contribution by the net gain can mislead, particularly when cancellation makes a cell exceed the net. We therefore make no claim that a percentage of a mechanism has been explained.

### 4.3 A compact event predictor retains useful performance

E106 uses the same 80 draws and all three boundaries: 1,536 fitting and 192 evaluation observations per draw, totaling 15,360 evaluation occurrences per configuration. Each number below is mean bits per scored boundary.

| Configuration | CTX - QY | CTX - YEND | CTX - EDGE | QY - EDGE |
|---|---|---|---|---|
| IT_EVA | 0.050811 | 0.068069 | 0.100670 | 0.049859 |
| IT_STA | 0.046512 | 0.032809 | 0.052349 | 0.005837 |
| ZL_EVA | 0.056584 | 0.077266 | 0.096903 | 0.040319 |
| ZL_STA | 0.053659 | 0.045770 | 0.059232 | 0.005572 |

QY improves on CTX in every source-fold mean. Full EDGE adds substantially more in EVA than STA; STA fold signs for the added benefit are mixed. Unit representation changes the size of the residual. QY is a normalized predictor, not a subtraction of the y/q cell from the full-model attribution.

### 4.4 The immediate neighbor is more predictive on matched targets

E107 uses only the final two targets: 1,024 fitting and 128 evaluation observations per draw, totaling 10,240 evaluation occurrences per configuration. Its levels must not be directly subtracted from E106 as if only the predictor had changed.

| Configuration | CTX - A | CTX - R | R - A | A - AR |
|---|---|---|---|---|
| IT_EVA | 0.053990 | -0.000731 | 0.054721 | -0.004204 |
| IT_STA | 0.048938 | 0.001017 | 0.047922 | -0.003926 |
| ZL_EVA | 0.053031 | 0.003499 | 0.049532 | -0.002249 |
| ZL_STA | 0.049773 | 0.004552 | 0.045221 | -0.001985 |

A beats CTX and R in every source-fold mean. Remote gains are small and not uniformly zero. AR loses to A on aggregate in every configuration, although some ZL fold results favor AR. These observations localize a predictive benefit under this model and budget; they do not establish a memoryless historical process.


Figure 1. Dots show the five reused development-fold means; bars show pooled means. The two panels share a scale. No confidence interval or independence claim is implied.

### 4.5 Fixed copying trajectories do not match this diagnostic

E108 reuses BASE and NO_SPECIAL original-Java trajectories with seeds 19 and 55, fitting one and evaluating the other in both directions. Sixteen draws per direction yield 2,048 evaluation occurrences per row. No new generation occurred. The internal initialization remains manuscript-informed. NO_SPECIAL changes one branch, but diverged trajectories are not paired counterfactual outputs.

| Configuration | CTX - A | R - A | A - AR |
|---|---|---|---|
| BASE_19_to_55_EVA | -0.000083 | -0.000958 | -0.000314 |
| BASE_19_to_55_STA_IT | 0.000625 | -0.000568 | -0.000366 |
| BASE_19_to_55_STA_ZL | 0.000625 | -0.000568 | -0.000366 |
| BASE_55_to_19_EVA | -0.000827 | -0.001194 | -0.001113 |
| BASE_55_to_19_STA_IT | -0.001227 | -0.001632 | -0.000850 |
| BASE_55_to_19_STA_ZL | -0.001227 | -0.001632 | -0.000850 |
| NO_SPECIAL_19_to_55_EVA | -0.008154 | -0.002393 | 0.002207 |
| NO_SPECIAL_19_to_55_STA_IT | -0.003717 | 0.000252 | -0.000167 |
| NO_SPECIAL_19_to_55_STA_ZL | -0.003717 | 0.000252 | -0.000167 |
| NO_SPECIAL_55_to_19_EVA | -0.006483 | -0.003359 | -0.001037 |
| NO_SPECIAL_55_to_19_STA_IT | -0.007110 | -0.004703 | 0.000359 |
| NO_SPECIAL_55_to_19_STA_ZL | -0.007110 | -0.004703 | 0.000359 |

The registered native-minus-generator contrasts are all positive for adjacent gain and the A-over-R advantage. STA_IT and STA_ZL produce identical units on these generated pools; duplicate rows document compatibility, not replication. Only two seeds and fixed settings were tested. This rejects a match for the sampled configurations under this diagnostic, not the entire copying family.

### 4.6 A high coarse meeting rate is close to its inventory expectation

Table6 includes every frozen E712 configuration. Percentages have all observed
within-line boundaries as denominator; excess is in percentage points. The
two upper columns are conservative exact Cantelli bounds under the respective
reference, not population p-values. Original moments and both tails are retained.

| Configuration | Lines | Tokens | Boundaries | Observed % | FREE % | FIXED % | FREE excess pp | FIXED excess pp | FREE upper bound | FIXED upper bound |
|---|---|---|---|---|---|---|---|---|---|---|
| ZL / native / EVA | 682 | 5682 | 5000 | 84.460000 | 83.167015 | 84.281353 | 1.292985 | 0.178647 | 0.023775 | 0.190067 |
| ZL / native / STA | 682 | 5682 | 5000 | 83.140000 | 80.434930 | 82.875219 | 2.705070 | 0.264781 | 0.006390 | 0.112933 |
| ZL / witness_matched / EVA | 679 | 5647 | 4968 | 84.460548 | 83.182709 | 84.275717 | 1.277839 | 0.184830 | 0.024499 | 0.180222 |
| ZL / witness_matched / STA | 679 | 5647 | 4968 | 83.132045 | 80.451325 | 82.860526 | 2.680720 | 0.271519 | 0.006554 | 0.108420 |
| IT / native / EVA | 1575 | 14251 | 12676 | 83.693594 | 82.523836 | 83.320443 | 1.169758 | 0.373151 | 0.011549 | 0.026046 |
| IT / native / STA | 1575 | 14251 | 12676 | 81.926475 | 79.730537 | 81.513185 | 2.195938 | 0.413290 | 0.003814 | 0.025644 |
| IT / witness_matched / EVA | 679 | 5702 | 5023 | 84.630699 | 83.294795 | 84.434979 | 1.335904 | 0.195720 | 0.022169 | 0.167259 |
| IT / witness_matched / STA | 679 | 5702 | 5023 | 83.018117 | 80.294140 | 82.700880 | 2.723977 | 0.317237 | 0.006368 | 0.087667 |

Fixing the endpoint words brings the expected rate closer in every view.
This concerns one binary statistic, not an explained fraction of grammar,
meaning or all word order. It does not say that the manuscript is random.

### 4.7 Fine symbol identity retains much larger reference-relative structure

Table7 shows both primary information endpoints for all 16 reference cells. Bits
are finite TRAIN plug-in information per boundary. The displayed upper rank
uses the frozen conservative numerical tie rule and includes the observed case.
No reference draw reaches either primary observed value; the resolution limit
is explicit rather than reported as a zero probability.

| Configuration / reference | Total observed | Total mean | Total excess | Within observed | Within mean | Within excess | Upper numerator | Denominator |
|---|---|---|---|---|---|---|---|---|
| ZL / native / EVA / FREE | 0.209049 | 0.037013 | 0.172035 | 0.186618 | 0.028852 | 0.157766 | 1 | 1025 |
| ZL / native / EVA / FIXED_EDGE | 0.209049 | 0.038021 | 0.171028 | 0.186618 | 0.029842 | 0.156776 | 1 | 1025 |
| ZL / native / STA / FREE | 0.236521 | 0.060318 | 0.176203 | 0.201491 | 0.047094 | 0.154397 | 1 | 1025 |
| ZL / native / STA / FIXED_EDGE | 0.236521 | 0.062225 | 0.174296 | 0.201491 | 0.049083 | 0.152408 | 1 | 1025 |
| ZL / witness_matched / EVA / FREE | 0.209367 | 0.036843 | 0.172523 | 0.186777 | 0.028793 | 0.157984 | 1 | 1025 |
| ZL / witness_matched / EVA / FIXED_EDGE | 0.209367 | 0.037935 | 0.171432 | 0.186777 | 0.029775 | 0.157002 | 1 | 1025 |
| ZL / witness_matched / STA / FREE | 0.237621 | 0.060598 | 0.177023 | 0.202366 | 0.047214 | 0.155152 | 1 | 1025 |
| ZL / witness_matched / STA / FIXED_EDGE | 0.237621 | 0.062524 | 0.175097 | 0.202366 | 0.049213 | 0.153152 | 1 | 1025 |
| IT / native / EVA / FREE | 0.208024 | 0.019231 | 0.188793 | 0.186737 | 0.015222 | 0.171515 | 1 | 1025 |
| IT / native / EVA / FIXED_EDGE | 0.208024 | 0.021291 | 0.186733 | 0.186737 | 0.016996 | 0.169741 | 1 | 1025 |
| IT / native / STA / FREE | 0.230324 | 0.034507 | 0.195817 | 0.194029 | 0.027402 | 0.166627 | 1 | 1025 |
| IT / native / STA / FIXED_EDGE | 0.230324 | 0.037161 | 0.193163 | 0.194029 | 0.029491 | 0.164538 | 1 | 1025 |
| IT / witness_matched / EVA / FREE | 0.210728 | 0.034722 | 0.176006 | 0.192958 | 0.029608 | 0.163349 | 1 | 1025 |
| IT / witness_matched / EVA / FIXED_EDGE | 0.210728 | 0.036407 | 0.174321 | 0.192958 | 0.031209 | 0.161748 | 1 | 1025 |
| IT / witness_matched / STA / FREE | 0.240147 | 0.059057 | 0.181090 | 0.200966 | 0.046725 | 0.154241 | 1 | 1025 |
| IT / witness_matched / STA / FIXED_EDGE | 0.240147 | 0.061818 | 0.178329 | 0.200966 | 0.049245 | 0.151721 | 1 | 1025 |

Within-class excess spans 0.152–0.172 bits per boundary.
The reference cells are overlapping sensitivity views, not independent
manuscripts. These development observations do not support a language-specific
error rate or a causal conclusion. Full nonprimary terms and reference quantiles
remain in the E713 output, including their smaller and less extreme effects.

Table8 compares the earlier column-partner reference with the whole-word
references on the same strict native observed populations. Before compilation,
the exact observed locus/group membership, original word-length template and
per-line endpoint unit arrays are checked against unchanged E030 records.
The raw observed information agrees within the frozen numerical tolerance.
The older and newer numbers use different reference distributions and draw
counts; their contrast is not an isolated historical intervention.

| Configuration | Observed MI | Column mean | Column excess | FREE mean | FREE excess | FIXED mean | FIXED excess | Column draws | Word draws |
|---|---|---|---|---|---|---|---|---|---|
| ZL / native / EVA | 0.209049 | 0.037548 | 0.171500 | 0.037013 | 0.172035 | 0.038021 | 0.171028 | 100 | 1024 |
| ZL / native / STA | 0.236521 | 0.062415 | 0.174105 | 0.060318 | 0.176203 | 0.062225 | 0.174296 | 100 | 1024 |
| IT / native / EVA | 0.208024 | 0.021669 | 0.186354 | 0.019231 | 0.188793 | 0.021291 | 0.186733 | 100 | 1024 |
| IT / native / STA | 0.230324 | 0.037762 | 0.192563 | 0.034507 | 0.195817 | 0.037161 | 0.193163 | 100 | 1024 |

The fine ordering result is therefore consistent with the older E010 finding
under stronger, coherent whole-word references. It is not a new discovery of
neighbor dependence. Preserving line-edge words barely reduces this particular
fine-information excess, even though it matters for the coarse scalar rate.


Figure2. Every strict TRAIN configuration is shown. Upper panel: observed
END/START scalar rate minus exact reference expectation, in percentage points.
Lower panel: observed total endpoint information minus mean reference
information, in bits/boundary. The panels have different units. Each mark is
a source-bound point contrast, not a confidence interval, independent
replication or causal explained fraction. All plotted values link to Tables6–7.

### 4.8 Coarse subtraction is not within-class information

For X,Y and deterministic labels C=f(X), D=g(Y), the chain identity is

I(X;Y) = I(C;D) + I(X;D|C) + I(C;Y|D) + I(X;Y|C,D).

Thus total minus coarse includes both mixed terms as well as within-class
information. Table9 shows all terms of three fixed artificial cases. A mixed-
only residual can be positive even when within-fixed-class information is zero.
This is a mathematical interpretation check, not a verified error in another
author's published arithmetic or a claim to a new information identity.

| Artificial case | total | coarse | mixed_x_to_D_given_C | mixed_C_to_y_given_D | within_fixed_classes | residual | chain_sum |
|---|---|---|---|---|---|---|---|
| MIXED_C_TO_Y | 1.000000 | 0.000000 | 0.000000 | 1.000000 | 0.000000 | 1.000000 | 1.000000 |
| MIXED_X_TO_D | 1.000000 | 0.000000 | 1.000000 | 0.000000 | 0.000000 | 1.000000 | 1.000000 |
| PURE_WITHIN | 2.000000 | 1.000000 | 0.000000 | 0.000000 | 1.000000 | 1.000000 | 2.000000 |

Table11 retains the complete descriptive decomposition of each actual E712
TRAIN pair table. These observed plug-in terms are not individually claimed
to be bias-free population estimates. The reference distributions are separate
objects; total-minus-coarse must not be relabeled as within-class information.

| Configuration | total | coarse | mixed_x_to_D_given_C | mixed_C_to_y_given_D | within_fixed_classes | residual | chain_sum |
|---|---|---|---|---|---|---|---|
| ZL / native / EVA | 0.209049 | 0.000833 | 0.013783 | 0.007815 | 0.186618 | 0.208216 | 0.209049 |
| ZL / native / STA | 0.236521 | 0.001792 | 0.015368 | 0.017869 | 0.201491 | 0.234728 | 0.236521 |
| ZL / witness_matched / EVA | 0.209367 | 0.000813 | 0.013991 | 0.007786 | 0.186777 | 0.208554 | 0.209367 |
| ZL / witness_matched / STA | 0.237621 | 0.001791 | 0.015474 | 0.017990 | 0.202366 | 0.235830 | 0.237621 |
| IT / native / EVA | 0.208024 | 0.001406 | 0.010774 | 0.009106 | 0.186737 | 0.206617 | 0.208024 |
| IT / native / STA | 0.230324 | 0.002941 | 0.013106 | 0.020248 | 0.194029 | 0.227383 | 0.230324 |
| IT / witness_matched / EVA | 0.210728 | 0.000259 | 0.011355 | 0.006157 | 0.192958 | 0.210469 | 0.210728 |
| IT / witness_matched / STA | 0.240147 | 0.002469 | 0.015542 | 0.021170 | 0.200966 | 0.237678 | 0.240147 |

### 4.9 Operational definitions must agree before benchmark transfer

LR092 pinned the linked repository at commit5d50101b57957bc7feaa002cec01d1ce5b2b11d9.
The selected metric wrapper exports total/shuffled/retained information; a
class decomposition is not part of that reviewed wrapper's output. The greedy
tokenizer admits undeclared single-codepoint fallbacks. The parser's uncertainty
handling differs from our source-preserving strict views. These facts prohibit
silently transferring its thresholds or calling the datasets equivalent [7–8].

The isolated functions' numerical metrics agree with independent artificial
oracles, while selected analysis/verifier gate paths differ on abstract summaries.
Table10 preserves the fixed counts. Some abstract combinations may not be
achievable by a real corpus; these are not rates of errors in the manuscript,
the paper or naturally generated data. Different gates may have different
intended roles; an explicit executable definition is required before adoption.

| Synthetic operational question | Numerator | Denominator |
|---|---|---|
| Undeclared tokenizer fallback | 504 | 512 |
| Whole gate verdict differs | 234 | 2400 |
| MI component differs | 480 | 2400 |
| Bilateral component differs | 1200 | 2400 |

Only the declared isolated functions ran on artificial/in-memory inputs, not
foreign module initialization or the full CLI. A v26 import required by the
inspected dependency is absent from the pinned root listing/acquired files;
its availability elsewhere is unknown. Exact preprint-to-code edition linkage
and source reuse licensing remain unresolved. This is selected implementation
qualification, not a complete external replication or accusation of error.

## 5. What follows and what does not

**Observations:** the fixed local predictors retain useful development gains;
the tested copying trajectories fail that diagnostic; fine native endpoint
information exceeds both coherent word-order references. High coarse rates,
fine information, predictive loss and conditional ranks are distinct endpoints.

**Inference:** a model explaining the observed text needs a representation-
aware account of fine immediate-neighbor structure, not just an appropriate
inventory of word beginnings and endings. The present results constrain
specified models/references; they do not identify the historical process.

**Unresolved hypotheses:** language, spelling/allography, layout, uncertain
units/segmentation, copying and mixtures remain live. The y/q labels are not
known sounds. Neither witness agreement nor alternative unit conventions
supplies semantic independence. Hebrew/final-form, juniper, Indic and picture-
name proposals remain separate, unestablished hypotheses.

A proposed known word and its link to a writing location are additional inputs,
not consequences of a good statistical score. Recent known-source caption work
keeps a supplied documentary name, uncertain physical letters, object position
and modern taxon separate (E715–716). A source-image correspondence is not blind
reading accuracy. Such development controls illustrate the evidence gap; they
provide no Voynich plant name or translation and are not new quantitative
confirmation of this paper's boundary results.

## 6. Publication and next-evidence gates

This internal update is not ready for novelty claims or submission. A fuller
comparison with complete prior methods, specialist scrutiny, human authorship
and source/code rights review remains necessary. The algebra is standard
information theory; implementation qualification and source-linked controls
are candidate methodological contributions whose novelty has not been settled.
We have not read every cited full article or reproduced an external headline.

The priority is independently assessable physical and semantic evidence and
an explicit constrained forward model with new predictions. A future frozen
reading must explain material not used to propose it while retaining uncertain
units and alternatives. Reused TRAIN development folds cannot become untouched
validation by relabeling them; small prospective samples cannot erase adaptive
history. Whole-work exposed controls and oracle inputs remain declared.

Close the current local-predictor, generator, class-threshold and permutation
grids. Preserve these diagnostics for later named mechanisms rather than add
parameters to improve fit. No language or cipher family has been established
or broadly rejected, and no empirical percentage of decipherment is justified.

## 7. Reproducibility and verification scope

The [E717 protocol](../../../experiments/E717_BOUNDARY_PAPER_V02_PROTOCOL.md)
was registered after source experiments but before this new prose/compiler.
Original E110 cell definitions, tables and figure are preserved unchanged.
The new claim ledger records exact
source hashes, selectors, arithmetic and display rounding. The [audit](../../../results/E717/v2/independent_audit.json)
reconstructs every display and figure point without importing the compiler.

Source qualification includes 23 algebra fixtures,
4592 finite count questions and 25317 artificial
word orders; 10 isolated benchmark definitions and
20 fixtures; 28 exact-moment fixtures and
5035 moment questions. Native E712 independently checks
7230 overlapping line records, 62564 projections
and 2257 distinct origins. E713 replays 16384
draws and 113324032 boundary events. Software-control volume is
not independent historical evidence or a probability of correctness.

New figures receive visual review; prose interpretations are reviewed but not
formally proved by checksums or regex. Fresh verification covers current
checkpoint artifacts and exact input bindings; older manifests are linked
without claiming a fresh byte check of the entire historical archive. No new
model fit, native/protected-text evaluation, generator execution, cloud resource,
source download, contact or publication occurs in this synthesis.

## References

[1] Currier, P. Papers on the Voynich Manuscript. 1976 seminar papers, Guy/Reeds January 1992 transcription. [Retyped primary text](https://www.voynich.nu/extra/img/curr_main.pdf).

[2] Reddy, S. and Knight, K. What We Know About The Voynich Manuscript. 2011. [ACL W11-1511](https://aclanthology.org/W11-1511/).

[3] Smith, Emma May and Ponzi, Marco. Glyph Combinations across Word Breaks in the Voynich Manuscript. Author preprint internally dated July 2018; related journal article 2019. [Preprint](https://agnosticvoynich.files.wordpress.com/2019/06/glyph-combinations-across-word-breaks-in-the-voynich-manuscript-preprint.pdf).

[4] Bowern, C. and Lindemann, L. The Linguistics of the Voynich Manuscript. September 2020 author preprint; published 2021. [Preprint](https://lukelindemann.com/docs/annual_review_2020.pdf).

[5] Rozanova, Liudmila and Temerev, Alexander. A Glyph Is Not a Letter, a Token Is Not a Word, a Space Is Not a Space: What the Units of Voynichese Are Not. 2026. [arXiv 2608.17096v1](https://arxiv.org/abs/2608.17096v1).

[6] Timm, T. and Schinner, A. A possible generating algorithm of the Voynich manuscript. Online 2019 / volume 2020. [DOI](https://doi.org/10.1080/01611194.2019.1596999). Full text not read in this audit.

[7] Parisel, Christophe. Evidence of Layered Positional and Directional Constraints
in the Voynich Manuscript: Implications for Cipher-Like Structure.2026,
[arXiv2604.19762v2](https://arxiv.org/abs/2604.19762v2). Selected read ranges and
official/body date discrepancy retained in LR091; no full replication claimed.

[8] labyrinthinesecurity/currier-signatures, pinned
[commit5d50101b57957bc7feaa002cec01d1ce5b2b11d9](https://github.com/labyrinthinesecurity/currier-signatures/tree/5d50101b57957bc7feaa002cec01d1ce5b2b11d9).
Selected files/functions reviewed by LR092/E710; edition/CLI/license limits
apply. Public native examples/constants remain documentary-quarantined.
