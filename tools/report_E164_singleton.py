from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E164/v1');v=load(O/'validation.json');assert v['status']=='pass';s=load(O/'summary.json');m=load(O/'metrics.json');p=Path('reports/E164_SINGLETON_CERTIFICATE_REPORT.md');assert not p.exists();rows=[[z['arm'],z['role'],str(z['cases']),str(z['singleton_certificate_cases']),str(z['certificate_despite_all_frames_blank']),str(z['beam_nonempty_without_singleton_certificate']),str(z['beam_multiple_label_cases'])] for z in m];head='| Model arm | Construction | Cases | Singleton beats empty | Same, every frame blank | Beam text, no singleton certificate | Beam multiple labels |';table=head+'\n|---|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(z)+' |' for z in rows);cert=s['primary_certificates'];ctext='\n'.join(f"- {z['role']}, {z['base_index']}, repeat {z['repeat']}, T{z['T']}: label ID {z['best_singleton_label']}, log ratio {z['best_singleton_logratio']:.9f}." for z in cert);primary='PASS' if s['primary_pass'] else 'FAIL';secondary='PASS' if s['secondary_pass'] else 'FAIL';text=f'''# E164: Exact singleton-versus-empty CTC certificate

## Question and scope

Can an exact one-character probability calculation explain false model output without relying on beam search? This adaptive diagnosis reuses all E163 frozen score matrices. There is no fitting, changed decoding threshold, new image or manuscript exposure. [Protocol](../experiments/E164_singleton_protocol_v1.md), [preregistration](../data/metadata/E164_preregistration.json) and [exposure](../data/metadata/E164_exposure.json) preserve the scope.

## Calculation and proof

A CTC path collapsing to exactly one nonblank label k must contain one nonempty contiguous run of k, with blank before and after. A blank inside two runs would separate them into two repeated output labels. Divide each such path probability by the all-blank path probability: factors outside the run cancel. Thus P([k])/P([]) is the sum, over every possible run interval, of the product of exp(score[k]−score[blank]) inside that interval. A stable ending-run recurrence evaluates the same finite interval sum without enumerating every path.

A strictly positive log ratio for any singleton certifies that empty is not a maximum-posterior transcript under these fixed model scores. It does not certify writing in the image, the maximum transcript's identity, or the correctness of a letter. If every singleton ratio is nonpositive, multiple-character transcripts can still beat empty; there is no full-empty optimality certificate.

When blank-minus-k has minimum gap g>=0, each interval of length l has ratio at most exp(−l*g). There are T−l+1 intervals of that length. Summing those terms yields the reported conservative upper bound, with equality for a constant gap. This mathematical bound is not a fitted image-rejection threshold.

## Complete frozen result

All {s['matrices']} matrix cases and {s['singleton_ratios']} singleton ratios completed. Each model has 64 original and 64 software-repeat cases; duplicate whites and fixed-score reuse remain dependent controls.

{table}

Primary mechanism prediction **{primary}**: at least one paired_varied matrix has blank argmax at every position yet a positive exact singleton maximum. Secondary **{secondary}**: every nonempty one-label paired_varied E163beam result has a positive corresponding singleton ratio, nonvacuously ({s['secondary_single_label_beam_cases']} cases). Every multiple-label case is retained rather than reduced to a singleton comparison. Across this finite grid, every nonempty beam result also has at least one positive singleton certificate, including cases whose selected transcript has multiple labels. This observation does not establish a complete algorithm for arbitrary scores.

Paired_varied exact certificates despite blank argmax everywhere:

{ctext}

![Exact toy probabilities and frozen repetition margin](../results/E164/v1/singleton_probability.png)

The toy panel uses four positions with blank probability 0.8 and one alternative probability 0.2 at each position. Exact transcript probabilities are empty 0.4096, one character 0.5008 and two characters 0.0896. Blank is strictly preferred at every position, but the one-character transcript has greater combined probability. The model panel shows all four preregistered repetitions of the fixed GaussianT40/A64 score block, not new physical scans or an independent noise sample.

## Verification and limits

{v['fixture_tests']} fixtures pass, including exhaustive toy path products, numerical extremes and original CTC/beam controls. An independent state-graph calculation checked all {v['singleton_ratios_verified']} ratios against the empty probability; maximum log-ratio difference{v['maximum_ratio_difference']:.3g}. All{v['independent_graph_probabilities']} graph probabilities, {v['independent_interval_bounds']} separate interval-length bounds,512 E163 beam matches and {v['metrics_verified']} metric rows were checked. {v['prior_unique_hash_checks']} prior sealed paths pass. [Validation](../results/E164/v1/validation.json), [all ratios](../results/E164/v1/outputs.jsonl), [metrics](../results/E164/v1/metrics.json) and [summary](../results/E164/v1/summary.json) preserve all results.

This is exact arithmetic about an imperfect known-script control model. Source labels remain editorial whole-line references with unresolved glyph/allograph/rights qualifications. Generated noise is not a representative sample of natural historical blank pages. The mathematical result is standard CTC path accounting; no novelty or decipherment claim follows. CAL/FINAL/author-test/native final sources remain closed. No GPU or Azure resource was needed.

## Next step

The [E165 proposal](../experiments/E165_design_brief.md) tests one fixed stronger empty-target coefficient with matched baseline/incorrect-label models and training budgets. Keep reading accuracy, strict generated-background refusal and reading-cost requirements separate. Preserve any failure, and require a distinct frozen source evaluation before interpreting transfer.

## Plain-language explanation

We asked whether a reader can prefer a character even though it favors silence at every individual position. We checked every possible placement of a single character, using a direct calculation that does not depend on the search decoder.

It can. In the small example above, silence is 80% likely at each of four positions. But adding up all the ways to place one character makes a one-character answer more likely than an empty answer. The same kind of effect appears in the trained reader's artificial-background scores, including cases where every position favors blank.

This explains one route to invented text. It does not prove that a guessed character exists on a page, reveal a Voynich sound, or identify a language. The calculation cannot rule out every longer answer when no single character beats silence. Next we will give empty training examples greater weight and check both whether false readings decline and whether real reading gets worse.
''';p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(header=head,rows=rows));print(dict(report=p.as_posix(),rows=len(rows)))
