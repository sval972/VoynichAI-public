from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E179/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass';p=Path('reports/E179_PREQUENTIAL_CACHE_REPORT.md');assert not p.exists()
rows=[['Normalization conditions',str(v['conditions_verified'])],['Exhaustive sequences',str(v['sequences_verified'])],['Prefix predictions',str(v['prefixes_verified'])],['Serialized states',str(v['serialized_states_verified'])],['Resumed predictions',str(v['resumed_predictions_verified'])],['Extreme-control predictions',str(v['extreme_controls_verified'])],['Scientific fixtures',str(v['fixture_tests'])],['Maximum log-loss difference',f"{v['maximum_log_loss_difference']:.6e}"],['Maximum prefix normalization error',f"{v['maximum_prefix_normalization_error']:.6e}"],['Maximum total probability error',f"{v['maximum_total_probability_error']:.6e}"],['Maximum same-count order difference',f"{v['maximum_same_count_order_difference']:.6e}"],['Prior sealed hashes',str(v['prior_unique_hash_checks'])]]
table='| Verified quantity | Value |\n|---|---|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in rows)
text=f'''# E179: Prequential count-cache qualification and its order limitation

## Question and scope

Before applying a page-local vocabulary cache to the existing Voynich TRAIN prediction archive, does its probability calculation normalize, use only past observations, survive serialization, and reveal its own inference limits? The [protocol](../experiments/E179_prequential_cache_protocol_v1.md), [registration](../data/metadata/E179_preregistration.json), [exposure](../data/metadata/E179_exposure.json) and [prior proposal](../experiments/E179_design_brief.md) precede every generated sequence. No manuscript text, image, language corpus or held-out source enters this experiment.

## Fixed calculation

For an externally supplied literal token length L, predict the current token before counting it:

q(w|L,past) = (past_count(w) + 20*q0(w|L))/(past_total(L) + 20).

The caller supplies a fixed normalized base q0 for each length. Separate length buckets and explicit page resets prevent cross-length/page count reuse. No strength, window, decay, tokenization or base-model selection occurs. Positive base probabilities as small as 2^-9000 are supported without exponentiating the whole tiny probability; zero base for observed tokens is outside this API's contract and rejected. State has explicit version, concentration, literal strings and bounded positive counts.

## Results and independent verification

{table}

All registered numerical predictions pass: 85 exact rational whole-sequence probability sums equal one; approximate prefix/total sums stay within 1e-12; sequence log losses and count-product references agree within 1e-10; all same-count order groups agree within 1e-10. Midpoint serialization gives bit-identical suffix predictions and end states. The [validation](../results/E179/v1/validation.json), [summary](../results/E179/v1/summary.json), [complete compressed ledger](../results/E179/v1/sequence_ledger.jsonl.gz) and [normalization totals](../results/E179/v1/normalization_conditions.json) preserve all cases.

The independent verifier reconstructs each prefix from literal history and uses exact rational rising factors for the complete sequence, rather than calling the cache code. It checks all 10,777 sequences across three finite same-length vocabularies and 64 mixed-length templates. It also reconstructs the serialized states and verifies 22 extreme positive/one-point predictions. Scientific fixtures cover update timing, length isolation, reset, invalid state/input and caps. Storage guards finish without events.

## Observation, inference and limits

The complete-sequence probability depends on the count of each word in each length bucket, not its order. In exact arithmetic this follows directly from the product of rising factors (20*q0(w)+j), divided by each bucket's factors (20+j). Enumerated order differences are only floating-point rounding at the reported scale. Individual prediction histories can change with order while their summed loss stays the same.

Therefore this unbounded count cache can measure a page's vocabulary persistence relative to a fixed baseline, but it cannot identify adjacent copying, original reading direction, syntactic word order or historical production. A future decaying/windowed cache would be a separately registered model with different properties. Numerical qualification is neither evidence that Voynich has this process nor a translation.

Ordinary cache modeling is prior art. [Kuhn1988](https://aclanthology.org/C88-1071/) was consulted as a primary publisher bibliographic record; [Grave/Joulin/Usunier2016](https://arxiv.org/abs/1612.04426v1) was consulted at abstract/metadata level, and its continuous hidden-state cache is not implemented here. A Blackwell/MacQueen1973 bibliographic lead remains full-text unreviewed: its preserved HTTP200 response is an access-challenge page, not the article. [Consultation scope](../data/metadata/E179_prior_art_consultation_scope.json) records these limits. The finite identity is rederived and checked here; no algorithmic novelty is claimed.

## Next step

Register a separate main-TRAIN-only evaluation using the already sealed E006 M2P token predictions and unchanged E005 development folds, separately for every transcription/uncertainty view. Preserve original strings, baseline losses, group assignments and supplied lengths. Reset counts at page boundaries; keep all development pages and losses. Improved page-local likelihood would be vocabulary-persistence evidence, with semantic and historical attribution still unresolved. No validation/test/CAL/FINAL exposure is authorized by this numerical result.

## Plain-language explanation

The question is whether a simple memory can make reasonable predictions: after seeing a word on a page, it should become easier to predict that word again. We tested this memory on every possible short example in several small invented vocabularies, checking it against exact arithmetic and restarting it halfway through each example. All checks passed.

An important limitation is now explicit: for this particular memory, shuffling the same words leaves the final total prediction score unchanged. It can tell us that a page reuses words, but cannot tell us that one word follows another for a grammatical reason or that a scribe copied a nearby word.

No Voynich material was analyzed here. The next experiment will apply the qualified calculation to existing training-page predictions. Even a useful improvement would help describe the manuscript's patterns; it would not tell us what the words mean.
'''
p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(rows=rows));print(dict(report=p.as_posix()))
