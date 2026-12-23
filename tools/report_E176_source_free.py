from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E176/v2');v=load(O/'validation.json');assert v['status']=='pass';s=load(O/'summary.json');T=load(O/'timing.json');p=Path('reports/E176_RECURRENT_NUMERICAL_REPORT.md');assert not p.exists()
def table(h,rows):return '| '+' | '.join(h)+' |\n|'+'---|'*len(h)+'\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)
rows=[[z['D'],z['H'],z['T'],f"{1000*z['mean_seconds_per_update']:.4f}",f"{1000*z['maximum_seconds_per_update']:.4f}"] for z in T];auditrows=[['Forward logits',f"{v['maximum_forward_difference']:.8e}",'1e-10'],['Normalized objective',f"{v['maximum_normalized_loss_difference']:.8e}",'1e-8'],['Parameter gradients',f"{v['maximum_parameter_gradient_difference']:.8e}",'1e-10'],['Input gradients',f"{v['maximum_input_gradient_difference']:.8e}",'1e-10'],['Directional derivatives',f"{v['maximum_normalized_direction_error']:.8e}",'1e-6']]
text=f'''# E176: Source-free recurrent mathematics and CPU timing

## Question and architecture

Before training another manuscript reader, does the proposed bidirectional implementation compute the intended scores, losses, derivatives and full optimizer states? The architecture and earlier implementation were documented before E174 CAL exposure. It uses ordinary tanh recurrence in both directions, zero boundary states and the existing constant input feature as bias. Coarse41/hidden24 has4,688parameters; fine81/hidden18 has4,748. These are approximately, not exactly, the historical feedforward budgets. [Pre-CAL design](../experiments/E176_recurrent_design_brief_v2.md), [protocol](../experiments/E176_source_free_protocol_v1.md), [registration](../data/metadata/E176_preregistration.json), [exposure](../data/metadata/E176_exposure.json).

Bidirectional recurrence and CTC are established methods, not a new algorithm: [Schuster and Paliwal, 1997](https://deeplearning.cs.cmu.edu/S22/document/readings/Bidirectional%20Recurrent%20Neural%20Networks.pdf), [Graves et al., 2006](https://www.cs.toronto.edu/~graves/icml_2006.pdf). Only selected methods/formalism were checked for this attribution; this is not a replication of their empirical benchmarks.

## Complete numerical grid

Seven fixed input/hidden/time combinations and three seeds yield21initializations and78objectives. Generated normal numeric arrays are the only model inputs. Empty, single, repeated and alternating targets exercise all32emission classes, including documentary punctuation. No manuscript text, pixels or feature archive is parsed; historical bytes are hashed only for integrity.

Every objective is compared against independently coded scalar recurrence, full scalar backward propagation and a complete CTC state graph. All {v['parameter_gradient_coordinates']} parameter-gradient and {v['input_gradient_coordinates']} input-gradient coordinates agree. Two seeded directional checks per objective give156checks. Exhaustive enumeration checks {v['exhaustive_target_masses']} target masses at one or three time steps. All148fixtures pass, including time reversal, repeated/empty/infeasible targets, dimension bounds, no mutation and optimizer replay.

{table(['Quantity','Maximum independent discrepancy','Frozen tolerance'],auditrows)}

The numerical prediction is **PASS**. [Independent validation](../results/E176/v2/validation.json), [case checks](../results/E176/v2/independent_case_checks.json), [generated case records](../results/E176/v2/cases.json).

## Source-free CPU timing and saved-state replay

Each condition uses three warmups then five timed synthetic objective-and-Adam updates. Timing is descriptive, hardware dependent and does not predict manuscript convergence.

{table(['Inputs','Hidden per direction','Time steps','Mean update ms','Maximum update ms'],rows)}

All54optimizer updates and complete weight/momentum/variance/step states at steps8/9 replay exactly. Native flushed archives retain every generated input, initialization, gradient, direction and timing checkpoint. {v['prior_unique_hash_checks']} earlier sealed paths retain their hashes. [Timing records](../results/E176/v2/timing.json), [summary](../results/E176/v2/summary.json).

## Preserved stopped execution and limits

The first worker stopped after one saved case because its case counter did not advance: the immutable archive writer refused to overwrite case000. This was a bookkeeping assertion, not an I/O or storage error. Its code, two partial arrays and log remain. [Execution amendment](../data/metadata/E176_execution_amendment_v2.json) records the distinct v2 output directory and unique case indices, without changing models, grid, targets or tolerances. The amendment was committed before the complete rerun. All storage guards recorded no new events.

Qualification proves bounded numerical agreement on this grid, not universal correctness, training stability, reliable reading, source transfer or natural-paper refusal. Standard tanh recurrence can lose information across long lines; this grid does not prove that it learns useful long context. No known or Voynich manuscript model has been fitted here. No GPU, Azure, publication or contact.

## Next step

A separate [E177 FIT-only training contract](../experiments/E177_recurrent_FIT_protocol_v1.md) retains all176practice lines,600balanced rounds, every paired/mismatched arm and all previous plus new synthetic backgrounds. Record a conservative duration from these timings and actual fixed FIT lengths, then notify before launch. CAL is excluded from fitting and architecture selection; final sources remain closed.

## Plain-language explanation

The planned reader can look along an entire image line in both directions. Before giving it any manuscript training, we checked that its calculations and learning signals match separate calculations we wrote for the same generated numbers.

Those checks passed, including saving a learner and continuing it without changing the result. We also measured how long small CPU updates take. A simple file-numbering mistake stopped the first attempt safely; we kept that attempt and fixed the bookkeeping in a new version.

This is software qualification, not a new reading discovery. We have not shown that wider context helps on handwriting, that the model can avoid inventing text, or that any Voynich symbol has a known meaning. Next we can run the separately planned practice-only comparison, keeping every failed check visible.
'''
p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(audit_rows=auditrows,timing_rows=rows));print(dict(report=p.as_posix(),numeric_prediction='PASS'))
