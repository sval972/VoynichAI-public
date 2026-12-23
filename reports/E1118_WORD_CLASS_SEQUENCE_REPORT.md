# E1118 — Two word classes do not earn a sequential writing explanation

27 October 2026. TRAIN development only. CRITERION_NOT_MET; independent scalar
audit PASS. This report does not change the original fitting recipe or thresholds.

## Plain-language explanation

**Question.** Could two kinds of words, following one another in a hidden
sequence, explain more of the manuscript than the known local boundary rule?

**Approach.** Fit two word classes on other manuscript leaves. Compare a law
that redraws the class independently with a law that lets the preceding class
influence the next. Both assign probabilities to complete words, including
unfamiliar words. Test against the same fixed boundary baseline, and generate
text to check the q/y tendency and repetition. Keep the two transcriptions and
two unit systems separate. These are repeatedly used training leaves.

**Findings.** The sequence law loses about 1.82–1.84 bits per complete word against
the boundary baseline, giving the observed words substantially less probability.
Its advantage over independent classes is small and uncertain in ZL, and negative
in IT. Nevertheless its generated text passes both registered surface checks.
Matching those features therefore does not make this a successful full writing
model. Every registered primary predictive comparison fails.

**Limitations.** This constrains one two-class law with a fixed fitting procedure.
It does not reject grammar, hidden structure, meaningful language or every model
with word classes. The emission law can overconcentrate probability on familiar
words; its large baseline loss cannot be attributed exclusively to sequencing.
The independent-class comparison is the more direct sequence diagnostic. The
classes have no established meanings, sounds or historical identities.

**Next step.** Close this model version without adding states, changing smoothing,
choosing an earlier fitting step or retuning the seeds. Select a different
manuscript uncertainty through a bounded prior-work check. An edge-preserving
neighbor-similarity proposal is already covered by E022 and is not a new test.
Consider a distinct layout-conditioned spelling mechanism only if its complete
predictions differ from the earlier positional-tail and q-prefix tests.

## Frozen comparison and evidence

[Protocol](../experiments/E1118_WORD_CLASS_SEQUENCE_PROTOCOL.md),
[preregistration](../data/metadata/E1118_preregistration.json),
code freeze. All input, baseline and
code identities are frozen. No new source, image, VAL, FINAL or provider TEST.
E1117 remains an original closed producer partial; its unsupported validation
unit and group observation supplied no alphabet, feature or correction here.

BASE is the exact original E1112 RAW_QY proper stopped whole-word law. IID2 and
CHAIN2 share two normalized empirical/BASE word emissions per observed context,
with shrink strength20. The context is supplied role and preceding-y status.
CHAIN2 adds one transition degree of freedom; IID2 redraws from its body-class
mixture. Both have independent initial-class distributions and reset at each
line. First word, word-slot count and boundaries are supplied. No target length,
future word or posterior decoded class conditions a predictive score.

Twenty fixed smoothed posterior-count updates run for every model/fold/view.
This is a specified estimator, not globally optimal learning or an exact Bayesian
posterior. Initialization and all20checkpoints, training losses, weighted counts,
priors, transitions, predictions and generated trajectories are retained. There
are no positive training-loss changes across the800updates; maximum expected-count
residual3.331e-16. Better fitting on these training data is not predictive success.

The original five physical-group folds are unchanged. ZL has5000noninitial word
targets per view, IT12676; EVA/STA and witnesses overlap and are not independent
replications. All held groups and negative contributions remain in the summaries.

## Complete-word predictive results

Positive gains favor CHAIN2, in bits per complete target word. Brackets are the
fixed-score whole-physical-group resampling ranges,2000draws/view with paired
draws for both contrasts. They omit refitting and adaptive selection uncertainty;
they are not calibrated probabilities of a historical mechanism.

| View | CHAIN2 over IID2, equal group | CHAIN2 over BASE, equal group | CHAIN2 over IID2, pooled |
| --- | ---: | ---: | ---: |
| ZL EVA | +.016816[-.024378,+.054264] | -1.821695[-1.990536,-1.663409] | -.028991 |
| ZL STA | +.015433[-.025647,+.052576] | -1.830939[-1.994127,-1.677052] | -.031422 |
| IT EVA | -.035169[-.054736,-.012025] | -1.828024[-1.978901,-1.672077] | -.061252 |
| IT STA | -.036838[-.057438,-.012631] | -1.844580[-1.995593,-1.688734] | -.061775 |

IID2also loses against BASE: -1.838511/-1.846372/-1.792854/-1.807742equal-group
bits in the same order. The primary requires both CHAIN2contrasts>.01with lower
range>0 in all four views; it is false in every view. ZL's equal-group sign versus
pooled sign is retained, not hidden by choosing one weighting. IT's sequence
increment is unfavorable under both weightings and throughout its fixed ranges.

The large BASEloss concerns the complete emission/estimator version. Its finite
weighted word tables receive most probability when fitted counts are large, with
a strength20BASEcomponent. Such concentration can penalize unfamiliar forms.
This explanation is a mathematical limitation, not a separately scored native
subgroup result or permission to repair the failed model. The small CHAIN2/IID2
contrast compares the same emission freedom, but does not prove all temporal
word structure absent.

## Generation and joint criterion

All trajectories complete without a256-unit censor. Two fixed seeds per fold and
model are generated on original line templates. Generated predecessor endings
set later boundary contexts; state draws and complete words are generated rather
than supplied. Existing E1112BASEgeneration summaries are reused by hash.

| View | CHAIN2 q/y rate difference, two repetitions | Mean absolute group recurrence error, two repetitions | Frozen BASE mean recurrence error |
| --- | ---: | ---: | ---: |
| ZL EVA | .245684/.235492 | .073198/.075702 | .077267 |
| ZL STA | .199831/.248876 | .077134/.071562 | .074472 |
| IT EVA | .213252/.212106 | .084776/.079726 | .081435 |
| IT STA | .210626/.213234 | .087308/.081680 | .085339 |

Both joint surface checks pass in all views: positive q/y difference in both
repetitions, and mean recurrence error within frozen BASE+.02. The predictive
failure remains CRITERION_NOT_MET. These coarse features cannot rescue it or
certify a full manuscript imitation, source language or translation.

## Verification, preservation and scientific consequence

Twelve source-free tests passed before native fitting, including exact hidden-path
enumeration for densities/gamma/xi, a manual one-step count update, scalar versus
NumPy all20updates, identical-row reduction, empty/single sequences, proper empty
context fallback, support refusal, history filtering, snapshot isolation, seeded
sampling/censor, paired group bootstrap, a persistent teacher and a state-independent
identity control. The existing qualified complete-word/EOS instrument is reused.

The independently coded scalar auditor reconstructed original source memberships,
folds, contexts, exact baseline counts/densities, all parameter checkpoints,
filtered predictions, group scores, bootstrap draws and full generated discrete
trajectories. It does not import the production state model or score functions.
The qualified E1112word oracle/count builder is explicitly shared prior machinery,
not independent historical evidence. Final audit counts and runtime are recorded
in its machine receipt: 176,760 exact baseline densities, 800 update checkpoints
(plus 40 initializations), 35,352 evaluated targets with filtered states, 141,408
generated words across 80 batches, and 8,000 paired bootstrap draws. All checks
pass. Audit runtime 205.27 seconds; no post-outcome tolerance, code or threshold change.

Production 661.03 seconds, CPU only. Outputs before the final manifest are about
78.3 MB. Every phase has a 900-second cap and repository-local outputs limited
to 256 MiB. Original production output freeze, source-free test log,
producer/auditor logs, all checkpoints and original old studies remain. No model
search, selected best checkpoint, new alphabet, image reading, heldout use, push,
contact, cloud or reset. No certified intermediate breakthrough, recovered sound,
key, historical writing process, word meaning or language preference follows.

Close this exact two-class/strength/update/initialization version. Preserve the
negative predictive result alongside the positive surface diagnostics. The next
study must change a scientific uncertainty rather than rescue this model grid.
