from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))

old=Path('papers/boundary_prediction/v0.1/manuscript.md').read_text(encoding='utf8')
first=old.index('## 1. Research position and prior work')
doc='''# What local boundary prediction and conditional references establish in Voynich transcriptions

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
keeping line-edge words fixed leaves {{N:fixed_scalar_excess_min}}–{{N:fixed_scalar_excess_max}}
percentage points of excess. Fine endpoint information nevertheless exceeds
the complete-word reference mean by {{N:total_excess_min}}–{{N:total_excess_max}}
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

'''+old[first:]
needle='## 3. Predictors and endpoints'
addition='''The new inventory/reference analyses use all strict eligible TRAIN lines
from unchanged E030 records. For each witness, the native cohort and its frozen
witness-matched cohort are separate; EVA and canonical STA remain separate.
The {{N:configurations}} configurations overlap. Strict policies omit uncertain
or ineligible lines rather than repairing words. Per-word STA code lists retain
their existing source spans; the two characters in a serialized unit identifier
are not treated as separate historical signs. The extra analyses neither open
native validation/test text nor validate the historical units or boundaries.

'''
doc=doc.replace(needle,addition+needle)
needle='## 4. Results'
addition='''### Complete-word reference definitions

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

'''
doc=doc.replace(needle,addition+needle)
start=doc.index('## 5. What follows and what does not')
end=doc.index('## References',start)
new='''### 4.6 A high coarse meeting rate is close to its inventory expectation

Table6 includes every frozen E712 configuration. Percentages have all observed
within-line boundaries as denominator; excess is in percentage points. The
two upper columns are conservative exact Cantelli bounds under the respective
reference, not population p-values. Original moments and both tails are retained.

{{T6}}

Fixing the endpoint words brings the expected rate closer in every view.
This concerns one binary statistic, not an explained fraction of grammar,
meaning or all word order. It does not say that the manuscript is random.

### 4.7 Fine symbol identity retains much larger reference-relative structure

Table7 shows both primary information endpoints for all reference cells. Bits
are finite TRAIN plug-in information per boundary. The displayed upper rank
uses the frozen conservative numerical tie rule and includes the observed case.
No reference draw reaches either primary observed value; the resolution limit
is explicit rather than reported as a zero probability.

{{T7}}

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

{{T8}}

The fine ordering result is therefore consistent with the older E010 finding
under stronger, coherent whole-word references. It is not a new discovery of
neighbor dependence. Preserving line-edge words barely reduces this particular
fine-information excess, even though it matters for the coarse scalar rate.

![Inventory rates and fine information answer different questions](inventory_and_information_v1.png)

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

{{T9}}

Table11 retains the complete descriptive decomposition of each actual E712
TRAIN pair table. These observed plug-in terms are not individually claimed
to be bias-free population estimates. The reference distributions are separate
objects; total-minus-coarse must not be relabeled as within-class information.

{{T11}}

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

{{T10}}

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
The new [claim ledger](../../../results/E717/v1/claims.json) records exact
source hashes, selectors, arithmetic and display rounding. The [audit](../../../results/E717/v1/independent_audit.json)
reconstructs every display and figure point without importing the compiler.

Source qualification includes {{N:chain_fixtures}} algebra fixtures,
{{N:chain_questions}} finite count questions and {{N:word_orders}} artificial
word orders; {{N:isolated_functions}} isolated benchmark definitions and
{{N:isolated_fixtures}} fixtures; {{N:moment_fixtures}} exact-moment fixtures and
{{N:moment_questions}} moment questions. Native E712 independently checks
{{N:line_checks}} overlapping line records, {{N:word_projections}} projections
and {{N:source_origins}} distinct origins. E713 replays {{N:reference_draws}}
draws and {{N:boundary_events}} boundary events. Software-control volume is
not independent historical evidence or a probability of correctness.

New figures receive visual review; prose interpretations are reviewed but not
formally proved by checksums or regex. Fresh verification covers current
checkpoint artifacts and exact input bindings; older manifests are linked
without claiming a fresh byte check of the entire historical archive. No new
model fit, native/protected-text evaluation, generator execution, cloud resource,
source download, contact or publication occurs in this synthesis.

'''
doc=doc[:start]+new+doc[end:]
doc+='''
[7] Parisel, Christophe. Evidence of Layered Positional and Directional Constraints
in the Voynich Manuscript: Implications for Cipher-Like Structure.2026,
[arXiv2604.19762v2](https://arxiv.org/abs/2604.19762v2). Selected read ranges and
official/body date discrepancy retained in LR091; no full replication claimed.

[8] labyrinthinesecurity/currier-signatures, pinned
[commit5d50101b57957bc7feaa002cec01d1ce5b2b11d9](https://github.com/labyrinthinesecurity/currier-signatures/tree/5d50101b57957bc7feaa002cec01d1ce5b2b11d9).
Selected files/functions reviewed by LR092/E710; edition/CLI/license limits
apply. Public native examples/constants remain documentary-quarantined.
'''
dest=Path('experiments/E717_manuscript_template_v02.md');assert not dest.exists();dest.write_text(doc,encoding='utf8')
print('Template prepared; older manuscript unchanged')
