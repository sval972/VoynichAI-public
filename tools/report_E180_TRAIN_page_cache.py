from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E180/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass';p=Path('reports/E180_TRAIN_PAGE_CACHE_REPORT.md');assert not p.exists();main=[];pooled=[];contrasts=[];subgroups=[]
for view,z in s['views'].items():
 a=z['scores'];base=a['M2P'];lex=a['M2P_LEX'];cache=a['M2P_PAGECACHE'];main.append([view,str(base['folio_groups']),str(base['pages']),str(base['tokens']),f"{base['folio_weighted_bits']:.6f}",f"{lex['folio_weighted_bits']:.6f}",f"{cache['folio_weighted_bits']:.6f}",f"{base['folio_weighted_bits']-cache['folio_weighted_bits']:+.6f}"]);pooled.append([view,str(base['characters']),f"{base['character_weighted_bits']:.6f}",f"{lex['character_weighted_bits']:.6f}",f"{cache['character_weighted_bits']:.6f}",f"{base['character_weighted_bits']-cache['character_weighted_bits']:+.6f}"])
 for c in z['contrasts']:
  lo,hi=c['fixed_score_folio_resampling_2_5_97_5'];contrasts.append([view,c['baseline'],f"{c['mean_folio_improvement_bits']:+.6f}",f"{lo:+.6f}",f"{hi:+.6f}"])
 a=load(O/view/'results.json')['subgroup_scores'];keys=sorted({(q['seen_earlier_on_page'],q['novel_to_fit'],q['missing_fitting_length']) for q in a})
 for key in keys:
  rows={q['model']:q for q in a if (q['seen_earlier_on_page'],q['novel_to_fit'],q['missing_fitting_length'])==key};base=rows['M2P'];cache=rows['M2P_PAGECACHE'];subgroups.append([view,'repeat' if key[0] else 'first','novel' if key[1] else 'known','yes' if key[2] else 'no',str(base['tokens']),str(base['characters']),f"{base['bits_per_character']:.6f}",f"{cache['bits_per_character']:.6f}",f"{base['nll_bits']-cache['nll_bits']:+.6f}"])
def table(h,rows):return '| '+' | '.join(h)+' |\n|'+'---|'*len(h)+'\n'+'\n'.join('| '+' | '.join(z)+' |' for z in rows)
status=lambda k:'PASS' if s[k] else 'FAIL'
text=f'''# E180: Small page-memory gains with weighting and lexical-reference limits

## Registered question and permitted data

Does one fixed page-local count memory improve the already frozen M2P character baseline? The [protocol](../experiments/E180_TRAIN_page_cache_protocol_v1.md), [preregistration](../data/metadata/E180_preregistration.json) and [exposure](../data/metadata/E180_exposure.json) precede cache scoring. The [E179 mathematical check](E179_PREQUENTIAL_CACHE_REPORT.md) qualifies the calculation and explicitly establishes that its total cannot measure word order.

Only the six E006 main-TRAIN development prediction archives are parsed. Original transcription witnesses, strict/split/join uncertainty policies, 25-codepoint alphabet, supplied strings/lengths/boundaries and E005 five-fold physical-leaf assignments remain unchanged. Global corpus files and held-out text are not parsed; no image/CAL/FINAL source is acquired. Every original M2P and M2P_LEX baseline is reproduced within1e-10. Exposed training folds make this adaptive development, not pristine confirmation.

## Fixed conditional predictor

For each page and supplied length, q=(past_count(word)+20*q0(word))/(past_total(length)+20). q0 is the archived normalized M2P probability, fixed within view/fold. Current words are scored before observation. The literal locus prefix defines page; counts do not cross pages, witnesses or folds. Both sides retain the original physical-leaf fold/group.

The archived row order supplies a reproducible observation sequence, not a historical reading order. Saved output groups each page's rows in their original within-page order. Earlier words from an excluded development page are conditional context observations only; no global base is fitted on them. The predictor therefore answers a sequential-context question rather than independent prediction without any page observations. No alpha, decay, window, order or threshold was searched.

## Primary: equally weighted physical leaves

{table(['View','Leaves','Pages','Tokens','M2P bits/char','Global LEX bits/char','Page cache bits/char','M2P minus cache'],main)}

All-view primary improvement over M2P: **{status('all_views_improve_M2P')}**. All-view improvement over the fixed M2P_LEX reference: **{status('all_views_improve_global_LEX')}**. Positive differences favor the page cache. The IT strict/split/join rows are identical, so these six rows contain four distinct analysis views, not six independent replications. A physical group can contain several manuscript pages, especially foldouts; it is not necessarily a single side.

## Secondary: weighting every admitted character equally

{table(['View','Characters','M2P bits/char','Global LEX bits/char','Page cache bits/char','M2P minus cache'],pooled)}

The primary improvement is small, and weighting changes its interpretation: only ZL strict improves pooled-character loss over M2P. This does not invalidate the registered primary result; both summaries answer different weighting questions and are retained. The page cache beats global LEX in primary loss only for ZL strict; pooled loss beats global LEX in none of the views.

## Fixed-score physical-leaf resampling

{table(['View','Reference','Mean improvement','2.5% resample quantile','97.5% resample quantile'],contrasts)}

Each contrast uses2,000 deterministic whole-physical-leaf draws of the already computed differences, without refitting. These are conditional resampling ranges, not population confidence intervals, independence guarantees or p-values. Shared base-model fits, adaptive development and related handwriting remain outside that resampling calculation.

## First-occurrence cost versus repeat benefit

{table(['View','Page status','Global-fit status','Missing length','Tokens','Characters','M2P bits/char','Cache bits/char','Total saved bits'],subgroups)}

Global-fit known/novel status is inherited unchanged from E006. The count model dilutes the base on a new word after other words of that length have appeared; first occurrences cannot benefit. Previously seen words can benefit from the empirical page counts. These descriptive categories are determined by canonical observation order, while the total is exchangeable. They are not word meanings or independently established lexical units.

## Independent checks and interpretation

All {v['token_predictions_verified']:,} token predictions across564page-view records are independently reconstructed from permitted archived histories. These counts include duplicated IT views and overlapping witness/policy material, not unique independent tokens/pages. {v['fixture_tests']} fixtures pass; {v['serialized_states_verified']:,} midpoint/end states and {v['resumed_predictions_verified']:,} suffix predictions,24,000bootstrap draws and all aggregates are checked. Maximum token-loss difference is{v['maximum_token_loss_difference']:.4e}; page count-product and reverse-order discrepancies are at most{max(v['maximum_count_product_difference'],v['maximum_reverse_order_difference']):.4e}<1e-10. All{v['prior_unique_hash_checks']}prior hashes pass. [Validation](../results/E180/v1/validation.json) and [summary](../results/E180/v1/summary.json) retain full results. Storage guards finish without events.

Observation: this fixed conditional model gives small primary gains, with reference/weighting limitations. Inference: the particular word-count memory has limited incremental predictive value relative to the existing character/lexical models in these exposed views. Hypothesis, still untested: some words might be concentrated on particular pages. This experiment does not compare observed allocation against a page-allocation null, so it cannot establish that hypothesis or attribute it to subject matter, writer, transcription or a generation mechanism. E007's original unsupported hand/Currier/illustration contrasts remain unchanged.

The same page word multiset gives the same summed cache probability under reversal or shuffling. Thus this result provides no adjacency, syntax, reading-direction, nearby-copying, language or semantic evidence. No new held-out text is exposed and no decipherment is established.

## Next step

Preserve this single-strength result rather than tuning it until it wins. A separately registered, source-free-qualified allocation control can ask whether literal words are unusually concentrated on pages while preserving supplied lengths and specified broader strata. Within-leaf and within-development-fold controls would answer different questions, neither identifying meaning or historical causation. Source fidelity and independent image reading remain unresolved in their separate lanes.

## Plain-language explanation

We gave a predictor a small memory of words already seen on the same page. We used existing training-page records and checked every prediction against a separate calculation. We did not train on reserved pages or change any spelling or word boundary.

The memory helped a little when each physical leaf had the same weight, but it usually did worse than our earlier whole-word model. When long passages received more weight because they contain more characters, most of the improvement disappeared or became a loss. Remembering repeats helps, but making room for those repeats also makes new words harder to predict.

This is a modest result about prediction, not a breakthrough in reading. The model would get the same total score if the page's words were shuffled, so it says nothing about grammar or what a word means. The next useful question is whether the manuscript puts words together on particular pages more than controlled redistributions would; that will require a separate experiment.
'''
p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(main=main,pooled=pooled,contrasts=contrasts,subgroups=subgroups));print(dict(report=p.as_posix(),primary=status('all_views_improve_M2P'),LEX=status('all_views_improve_global_LEX')))
