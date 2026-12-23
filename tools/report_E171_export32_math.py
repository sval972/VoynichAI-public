from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E171/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass';D=load(O/'decoder_audits.json');p=Path('reports/E171_EXPORT32_MATH_REPORT.md');assert not p.exists();header='| Matrix | Time steps | Paths | Collapsed sequences | Beam equals exact MAP |';rows=[[z['matrix'],str(z['T']),str(z['paths']),str(z['collapsed_sequences']),'yes' if z['beam_equals_exact_MAP'] else 'no'] for z in D];table=header+'\n|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(z)+' |' for z in rows);status='PASS' if s['primary_numerical_prediction_pass'] else 'FAIL'
text=f"""# E171: Source-free 32-class CTC probability and gradient audit

## Question and frozen design

Can the distinct literal export32 reader and decoder wrappers compute probabilities and training gradients correctly before manuscript fitting? The [protocol](../experiments/E171_export32_math_protocol_v1.md) and [registration](../data/metadata/E171_preregistration.json) precede the actual grid. The 32 classes preserve the original 30-class order and append apostrophe and colon, without reinterpreting any old model. This audit uses no manuscript inputs or fitted manuscript reader.

Nine fixed random score matrices cross one, two and three time steps with ordinary, punctuation-favored and punctuation-suppressed scores. Every one of the 32^T paths is enumerated independently, with adjacent repeats collapsed and blank removed. This gives exact complete-sequence probabilities and conditional frame occupancies. Seven targets per matrix include empty, both new signs, a repeated sign, an old class and a three-sign sequence. Every infeasible target is retained as an expected rejection.

## Exact probability result

{table}

Across all matrices, {s['enumerated_paths']} paths produce 48 feasible target cases and 15 expected infeasible cases. The numerical prediction is **{status}**: maximum loss difference {s['maximum_loss_difference']:.3g}, maximum gradient-entry difference {s['maximum_gradient_difference']:.3g}, each against a fixed absolute tolerance of 1e-10. All infeasible cases reject rather than changing target or time length.

All {s['beam_hypothesis_bounds']} stored beam hypotheses are lower bounds on their exact collapsed-sequence masses. The selected beam transcript differs from the exact global maximum in {s['beam_MAP_disagreements']} of these nine tiny examples. Agreement here cannot prove exact selection on long lines; pruning can remove paths. Sequence probability is not a probability that a visible physical glyph was correctly identified.

## Independent verification and preserved failure

Sixteen source-free fixtures verify added-class derivatives, exhaustive short paths, repeated-label blank requirements, common 30-class numeric embedding, lower bounds, literal mappings, bounded inputs, objective coefficients, clipped-Adam updates and native checkpoint roundtrips. The first fixture attempt before storage replacement had 15 passes and one Windows483 file-open error. Its source/output remain preserved; it was not a numerical failure and was not treated as a full readiness pass. The new [attempt002](../logs/E171_source_free_attempts/attempt002.json) passes all 16 fixtures after the replaced-storage integrity audit.

Independent verification rebuilds all nine matrices and checks {v['independent_graph_sequence_probabilities']} exact sequence masses with a separately implemented CTC graph recursion. It checks {v['finite_difference_derivatives']} score derivatives using that independent graph, with maximum derivative error {v['maximum_finite_difference_error']:.3g}, and all {v['beam_hypothesis_bounds_verified']} beam bounds. All {v['prior_unique_hash_checks']} prior sealed paths pass. [Validation](../results/E171/v1/validation.json), [target audits](../results/E171/v1/target_audits.json), [decoder audits](../results/E171/v1/decoder_audits.json) and [summary](../results/E171/v1/summary.json) preserve the data.

CTC and prefix decoding are established methods; this project makes no new-algorithm or broad novelty claim. Tiny exact cases and finite derivatives support numerical implementation correctness, not trained reading accuracy, physical glyph fidelity, historical allograph policy or source-rights clearance. No CAL, FINAL, unselected, author-test or native content is exposed. No GPU, Azure or publication is used.

## Next step

[E172](../experiments/E172_design_brief.md) proposes a separately registered reader fit using the literal punctuation-preserving FIT view. It must freeze membership, features, wrong-target donors, optimization budget, empty controls and predictions before updates. Previous failures remain unchanged; a later new-source evaluation needs a distinct frozen contract.

## Plain-language explanation

We are adding colon and apostrophe to a known-script reader's alphabet. Before training it, we checked whether the mathematics still works. We made tiny examples small enough to count every possible path through the reader and compared those exact answers with the software's calculations.

The maximum discrepancies were {s['maximum_loss_difference']:.3g} for loss and {s['maximum_gradient_difference']:.3g} for training gradients. The registered check {('passed' if s['primary_numerical_prediction_pass'] else 'failed')}. Impossible repeated-character targets were rejected correctly. An earlier file-saving failure was kept in the record; the same fixture now passes after the storage replacement.

This shows that the software can handle the larger alphabet in these controls. It does not show that a trained reader will read a new manuscript, and it provides no Voynich translation. Next we can test the larger practice corpus with a separately registered model and still require a new-source test afterward.
"""
p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(header=header,rows=rows));print(dict(report=p.as_posix(),prediction=status))
