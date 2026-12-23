from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E181/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass';rows=[]
for c in load(O/'case_results.json'):
 for z in c['scopes']:rows.append([c['case'],z['scope'],str(z['allocations']),str(z['tail_count']),f"{z['exact_conditional_tail']:.8f}",f"{c['observed']['folio_weighted_bits']:.8f}"])
def table(rows):return '| Generated case | Allocation scope | Unique allocations | Tail count | Exact conditional tail | Observed bits/char |\n|'+'---|'*6+'\n'+'\n'.join('| '+' | '.join(row)+' |' for row in rows)
p=Path('reports/E181_PAGE_ALLOCATION_CONTROL_REPORT.md');assert not p.exists();text=f'''# E181: Exact page-allocation controls distinguish broader group mixtures

## Question and fixed generated cases

Can a page-vocabulary test mistakenly describe differences between physical leaves as page-local evidence? The [protocol](../experiments/E181_source_free_allocation_protocol_v1.md) and [preregistration](../data/metadata/E181_preregistration.json) precede numerical outcomes. This source-free check uses invented words only; no Voynich, known-language or manuscript image material enters.

Five twelve-slot cases use four three-word pages: a leaf-only vocabulary difference, deliberate within-leaf page concentration, balanced mixed pages, mixed supplied lengths and one page per leaf. Words are opaque strings, not sound or meaning assignments. Fixed base probability1/2within each length and concentration20 match E179's qualified page count formula.

Each allocation retains the destination page/physical group/development fold/token length. Every donor is used exactly once. The two scopes redistribute words within physical-group×length or development-fold×length. Enumerating unique word assignments prevents repeated identical tokens from overweighting a configuration. Each conditional tail counts permitted allocations whose equal-group cache loss is no larger than the observed loss. Smaller loss means larger model probability; a small tail is not semantic evidence.

## Exact results

{table(rows)}

All four registered illustrative predictions pass. The leaf-only case gives a broad-fold tail6/924=0.0064935065, while the within-group tail is1: the latter cannot distinguish its identical page vocabularies. The deliberately page-local case gives within-group tail4/400=0.01. Balanced pages give within-group tail1. The single-page-per-group case is also uninformative within group even though the broad-fold tail is small.

These comparisons keep uninformative cases in the record. A test returning1because it cannot move words between relevant pages is a support limit, not evidence that all words are evenly spread. A broad-fold shuffle also removes leaf vocabulary differences, so its signal cannot be attributed specifically to variation between pages within a leaf.

## Mathematical and execution verification

All5,062unique allocations and10conditional exact tails are independently reconstructed from position combinations and rational page count products. All20,480possible twelve-slot token sequences across the five layouts are checked; every exact rational probability sum equals1. Maximum rational/log-loss discrepancy is{v['maximum_rational_loss_difference']:.4e}. {v['fixture_tests']}scientific fixtures pass, including2,048-token and2^-9000controls. All{v['prior_unique_hash_checks']}prior sealed hashes pass. [Validation](../results/E181/v1/validation.json), [case results](../results/E181/v1/case_results.json), [allocation ledger](../results/E181/v1/allocation_ledger.jsonl.gz) and [normalization ledger](../results/E181/v1/normalization_ledger.jsonl.gz) preserve complete outcomes. Storage guards finish without events.

The verifier does not import the production allocation/scoring implementation. This establishes mathematical and bookkeeping correctness on a small declared grid, not calibrated population inference for every manuscript. Standard count products and conditional redistribution are established statistical methods; no algorithmic novelty is claimed.

## Interpretation and next step

Observation: specified generated leaf-only and page-local mechanisms give different within-leaf controls, despite both having small broad-fold tails. Inference: a future native study must preserve and name its redistribution scope, support and uninformative denominators. Hypothesis: Voynich word identity might be concentrated on pages under one or both scopes; that remains untested here.

A separate E182 protocol should use only E180's preserved TRAIN archive, freeze both scopes/seeds/permutation count/statistic and keep all transcription views, supplied lengths and failures. Neither control establishes writing order, grammar, subject matter, language or historic production. E180's small primary gains and failed all-view lexical comparison remain unchanged. E007's original unsupported hand/Currier/illustration contrasts remain unchanged. The separate E177 numerical audit failure is preserved and is not resolved by this source-free statistic.

## Plain-language explanation

Imagine two leaves that use different vocabularies, but the pages on each leaf all use the same vocabulary. If we mix words across every leaf, the original arrangement looks special. If we mix only between pages on the same leaf, nothing changes. The broad result comes from differences between leaves; it does not show a difference between their pages.

We built that example and another with deliberate differences between pages, then tried every allowed short rearrangement and checked the answers with exact arithmetic. The control distinguished them as expected. It also recognized when a leaf with only one page gives us no useful comparison.

This is a check of our method, not a discovery about the manuscript. Next we can register the same two carefully named controls on existing training-page records. Any unusual concentration will still need an explanation and will not supply word meanings.
'''
p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(rows=rows));print(dict(report=p.as_posix()))
