_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E684: context helps select supplied readings, but a unique score can be wrong

## Plain-language explanation

**Question.** Once a known cipher's key supplies several possible readings,
can patterns learned from earlier pages choose the right reading on later pages?

**Approach.** Count letters and short letter sequences in the published German
answer for pages 1–73. Freeze two small models: one uses individual letter
frequencies (U0); the other uses the preceding two letters (M2). Each model
chooses its highest-scoring legal reading on pages 74–105. It cannot invent
letters for unknown signs. Freeze predictions before comparing later answers.

**Findings.** Among all 531 later-page lines, the letter model reads 173 exactly;
the context model reads 220 exactly. Both leave 234 incomplete lines unanswered.
The context model chooses a wrong string for 77 lines. It corrects 56 of the
letter model's mistakes while introducing nine mistakes on previously correct
lines. Neither model has tied best scores on the actual source.

**Significance.** This is a working demonstration that language context helps
resolve some ambiguity in an authentic cipher with a supplied key. It also
shows why a uniquely highest-scoring reading is insufficient evidence: the
context model is uniquely wrong on 77 later lines despite the supplied relation
allowing their published answers. The next problem is knowing when to trust a
selection, rather than merely finding a selection.

**Limitations.** The key, language and published answers were already known.
The whole work is exposed development material, so this is not a blind discovery.
“Exact” compares letter strings under the existing projection, which omits
spacing, case and punctuation and retains letters inside editorial markers.
This neither reads Voynich nor discovers its key or language.

**Next step.** Diagnose which supplied alternatives cause errors, and whether
the model can express uncertainty without presenting every unique score as a
reading. Keep this control bounded; a new prior score must not be mistaken for
evidence that an unknown Voynich key is correct.

## Registered outcomes, including every row

|Input group|Rows|U0 exact|U0 wrong|M2 exact|M2 wrong|Both abstain|
|---|---:|---:|---:|---:|---:|---:|
|Earlier-page model training|1,238|317|345|492|170|576|
|Later-page model probe|531|173|124|220|77|234|
|All exposed development|1,769|490|469|712|247|810|

There are no top-score ties on these source rows. The fully literal subset
contains 297 probe lines; M2 matches 220/297 (74.1%) there. Its exact coverage
over **all** probe lines is 220/531 (41.4%), compared with U0's 173/531 (32.6%).
These denominators describe different questions and must remain separate.
The net probe gain is 47 lines: 56 corrections minus nine regressions.

The 85 source-only singleton strings are preserved by both models. The same
810 incomplete lines abstain. The earlier page-51 LIPP/LIPEN relation mismatch
remains a wrong prediction under both priors; it is not repaired or excluded.
There are no relation mismatches among the later probe lines, so all 77 M2
probe errors are selection failures within a relation that admits the answer.

## Method and exposure boundaries

The E683 conditional 79-code relation and contextual reader are unchanged.
Training uses 1,238 BODY rows on numeric pages 1–73, totaling 46,631 projected
characters. The metadata mask is derived before reading answer payloads;
531 probe row byte blobs are skipped without JSON parsing in that stage.
The source alphabet contributes only supplied-key literal letters. Both
models have 31 outcomes including EOS and UNK; M2 has 577 observed contexts.

Both priors use the preregistered additive pseudocount 1/10, two BOS symbols
for M2, and an EOS probability for each line. Exact rational arithmetic ranks
whole-string probabilities. There is no length normalization, backoff, beam,
hyperparameter search, probe-based model choice or dictionary. Literal spaces
project to epsilon for the model while remaining part of cipher context.
An unknown on any reachable source path forces whole-line abstention.

All source paths are searched with a finite-state dynamic program. Duplicate
paths yielding the same string do not create false ambiguity. Up to two
distinct co-optimal strings are retained to distinguish unique/tied output;
ties would remain unresolved. A unique prior optimum is a statistical choice,
not a proof of historical reading. Published source split names do not turn
this designer-exposed control into protected validation/test material.

## Correctness and preservation

Nineteen scientific fixtures pass. The 1,024 seeded source-free questions
produce 2,048 model questions, checked against 2,994 exhaustive source paths;
they include 169 tied model outcomes, so tie handling is exercised even though
the actual source has none. Fixtures cover EOS, unknown contexts, epsilon and
multi-letter output, correlated repeat, duplicate paths and checkpoints.

An independent padded-ngram count reconstruction reproduces both complete
training models. A separately implemented **backward suffix** optimizer agrees
with the producer's forward Viterbi optimum on every one of 3,538 actual model
questions. It checks all 1,918 selected legal-path certificates, all scores and
evaluation rows, all training/probe role hashes, and every aggregate count.
The audit imports neither producer LM nor producer decoder. Shared frozen
source lattices, projection oracle and serialization are disclosed; E683
separately audited raw source origins and lattice construction.

All predictions were frozen before this experiment's probe scoring, and all
outputs before audit. Prior observation of the whole development work remains
disclosed. P1 finite-oracle agreement, P2 training-only counts, and P3 singleton/
partial invariance pass. No new source, image, native protected text, GPU,
CPU phases finished in seconds; all physical storage guards were clean.

[Protocol](../experiments/E684_EARLIER_ANSWER_PRIOR_RANKING_PROTOCOL.md),
full evaluation,
frozen models,
[independent audit](../results/E684/v1/independent_audit.json).
