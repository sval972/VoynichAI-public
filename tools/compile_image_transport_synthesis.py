from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E157/v1');r=load('data/metadata/E157_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['inputs'].items():assert sha(p)==h
cells=[];tables=[]
def value(p,keys):
 v=load(p)
 for k in keys:v=v[k]
 return v
def table(number,title,headers,rows):
 lines=[f'Table {number}. {title}','','| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']
 for label,specs in rows:
  displays=[]
  for column,(source,selector,style) in zip(headers[1:],specs):
   v=value(source,selector);display=f'{v:.2%}' if style=='percent' else str(v);cells.append(dict(table=number,row=label,column=column,source=source,source_sha256=sha(source),selector=selector,value=v,format=style,display=display));displays.append(display)
  lines.append('| '+label+' | '+' | '.join(displays)+' |')
 block='\n'.join(lines);tables.append(dict(table=number,title=title,block=block));return block
m150='results/E150/v1/metrics.json';M=load(m150);rows=[]
for B in (1,32):
 for arm,view in [('paired','actual'),('mispaired','actual'),('paired','blank')]:
  index=next(i for i,z in enumerate(M) if (z['beam_size'],z['arm'],z['view'],z['role'])==(B,arm,view,'development'));label=f'{arm}, {view}, beam {B}';rows.append((label,[(m150,[index,k],style) for k,style in [('decoded_codepoints','int'),('edit_errors','int'),('target_codepoints','int'),('CER','percent'),('exact_lines','int')]]))
T1=table(1,'Frozen linear model: posterior decoding and image ablation',['View','Emitted characters','Edits','Reference characters','CER','Exact lines'],rows)
rows=[]
for p,scope,role in [('results/E153/v1/metrics.json','Source1 FIT','source1_fit'),('results/E154/v1/metrics.json','Source2 new pixels','source2_transport')]:
 M=load(p)
 for arm in ('paired','mispaired'):
  for mode in ('greedy','beam32'):
   index=next(i for i,z in enumerate(M) if (z['arm'],z['mode'],z['role'])==(arm,mode,role));rows.append((f'{scope}, {arm}, {mode}',[(p,[index,k],style) for k,style in [('decoded_codepoints','int'),('edit_errors','int'),('target_codepoints','int'),('CER','percent'),('exact_lines','int')]]))
T2=table(2,'Frozen nonlinear model: practice and new-picture scopes',['View','Emitted characters','Edits','Reference characters','CER','Exact lines'],rows)
p='results/E155/v1/summary.json';T3=table(3,'Paired greedy ordering control',['Scope','Original edits','Permutation median','Minimum','Maximum','Draws worse than original'],[(label,[(p,['comparisons',i]+selector,'int') for selector in [['original','edit_errors'],['permutation_median_errors'],['permutation_min_errors'],['permutation_max_errors'],['original_better_than_permutation_count']]]) for i,label in enumerate(['Source1 FIT','Source2 exposed diagnostic'])])
p='results/E156/v1/metrics.json';T4=table(4,'Constructed background false output with empty references',['Model/decoder','Construction cases','Nonempty outputs','Inserted characters'],[(f"{z['arm']}, {z['mode']}",[(p,[i,k],'int') for k in ['lines','nonempty_outputs','decoded_codepoints']]) for i,z in enumerate(load(p))])
text=f'''# Image and sequence-reading controls for manuscript research

Internal methods note, version 0.3, VoynichAI, 2026-10-02. Unpublished. This additive edition preserves [version 0.2](../v0.2/manuscript.md), [version 0.1](../v0.1/manuscript.md), and all prior decoder/boundary/Arabic papers. Broad novelty, authorship, source rights and independent paleography review remain open.

## Abstract

A reader can improve its training score while remaining unusable on a new manuscript. This edition adds verified probability-summing decoding, a fixed nonlinear known-script model with explicit empty-input supervision, frozen new-picture transport and ordering/background stress controls. The practice-page character error falls to21%, but the new-picture error remains81%, with no exact lines. Correct feature order matters strongly on the practice page and only weakly on the second picture. Pure white inputs yield empty outputs, yet gray/shaded/noisy letter-free constructions produce unsupported characters. These finite controls motivate stricter data and evaluation gates; they establish no Voynich sound, language or translation.

## Sequence probabilities and supported reading

CTC assigns complete-sequence probability by summing blank/repetition-collapse paths. Its method and approximate best-path limitation are credited to Graves and colleagues' [primary ICML2006paper](https://www.cs.toronto.edu/~graves/icml_2006.pdf), selectively reviewed in E148. The project contributes no claim to inventing CTC or prefix decoding. Our forward/backward convention and gradients were checked independently against tiny exhaustive paths and numerical derivatives.

The E149bounded prefix decoder matches exhaustive complete-sequence probabilities in known-answer fixtures. Pruning retains lower bounds, not calibrated confidence; beam32is an approximation and larger beams need not improve edit accuracy. E150then fixes the earlier linear weights and scores both decoder and image controls. The blank-image ablation below is scored against the original development text for comparability; it is distinct from the true-empty-reference construction tests later in this note.

{T1}

More probable selected sequences and longer answers lower paired real-image error, while blank-image features emit633characters across23development rows at beam32. These unsupported outputs show why probability gain does not certify ink evidence. The old frozen readiness and ordering failures remain failures.

![Frozen linear decoder controls](../../../results/E150/v1/decoder_controls.png)

## Qualified source identity, roles and exposure

The retained source XMLs supply whole-line String exports, including spaces, editorial uncertainty and ligatures. Their exact archive/catalogue joins identify different shelfmarks, BnFheb.1349and34, in the same Ashkenazi/Biblical category with author-training designations and unspecified dates. Documentary shelfmark distinction does not establish independent scribes or a representative population.

Source1has65lines, of which42meet the unchanged whole-line export rule. Its original19FIT/23development eligible rows remain preserved in E143and earlier results. E153explicitly releases all42intoFIT before training. Source2XML text was already exposed in E083/E100; its pixels were kept unopened through final model and transport-contract freeze. The E154image was fetched through two bounded original-archive ranges, with exact filename/CRC/frame checks. Programmatic evaluation preceded visual review, and no source2label influenced training or changed feature rules. Thus this is qualified new-pixel transport, not historically pristine text validation.

Original source contours still overlap and cannot certify glyph ownership; source/editorial/allograph policies remain unresolved. The second page's34eligible rows are evaluated without internal mark cleaning or source repair. Sixteen whole marked rows remain excluded. Main native split/exposure records are separate; the final26Voynich test groups stay computationally closed.

## Frozen nonlinear fit and new-picture result

The emission network has one64-unit tanh hidden layer and30output classes, without recurrent state. Fixed masked/aspect-preserved gray images yield8vertical ink bins and five time-context positions plus a constant bias. Preprocessing uses the known source's RTL direction and does not assert Voynich direction. Both paired and cyclically mispaired arms share initialization/order/budget. Each source row is followed by a matched-time zero-ink sequence with an empty target. Real loss is normalized per target length, empty loss per input time; a joint clipped Adam update uses one step counter for both matrices.

Both arms receive200balanced epochs and16,800updates. No best-epoch, architecture or beam selection follows evaluation. Capacity, budget, source role expansion and null supervision changed together relative to the older pilot; no unique causal attribution follows their joint improvement.

{T2}

The paired practice result passes the predeclared source-fit engineering target and correctly handles fixed software blanks. New-picture paired beam32beats its wrong-label control by35edits, passing the deliberately modest transport comparison, but fails the stronger CER<=50%readiness marker. Zero new-picture lines are exact. Target-sequence loss ranks the mispaired arm better on this second scope even though edit score ranks paired better. These scores are distinct and neither yields a calibrated correctness probability.

## Ordering and output length

Permutation controls preserve feature-row multisets while changing adjacency and collapse; mean replacement preserves only the average. Overlapping context windows mean these transformations are not physical handwritten pages or independent tests of direction. The scopes are already exposed, so E155is exploratory diagnosis rather than a rescue evaluation.

{T3}

Paired greedy output lengths are534against671reference characters on source1and330against681on source2. Let N count nonblank argmax frames and R count neighboring equal nonblank frames: collapsed greedy length is exactlyN−R. Summed per-line absolute length lower bounds account for137of145practice edits and365of557new-picture edits. These bounds do not identify missing physical marks. Full optimal edit-operation sets preserve marginal deletion/insertion/substitution ranges rather than selecting an arbitrary alignment or treating incompatible extrema as one alignment.

## Empty-input stress beyond pure white

E156freezes four feature-time lengths, four letter-free background families and four amplitudes. The64construction cases contain16deliberately repeated white controls and52distinct pixel hashes. No writing is inserted. Constant gray, horizontal/vertical shading and Gaussian noise are generated by pinned recipes, quantized to uint8and passed through unchanged preprocessing.

{T4}

All white controls remain empty. Paired nonempty outputs occur at the strongest amplitude in this finite grid. The noisy construction has mean191andSD64before clipping, so it is a strong synthetic shift rather than a measured ordinary-paper failure rate. Beam32increases unsupported output relative to greedy. Empty-reference CER is undefined; insertions and nonempty counts are the appropriate measures.

![Constructed background refusal stress](../../../results/E156/v1/background_refusal.png)

These results do not establish how often an actual scanned blank, unknown symbol or historical allograph will be falsely read. They demonstrate that white-input refusal is narrower than robust refusal. No post-failure threshold, subset or retraining is selected.

## Integrity and limitations

Protocols, raw sources/checksums, source spans, role/exposure changes, every output, checkpoints and independent verifiers remain in E149–E156. Failed verification attempts are preserved: clipping arithmetic ordering was aligned for exact replay, and independent floating mean reductions required a documented machine-precision tolerance while raster/mask bytes stayed exact. Frozen models and scientific results were unchanged. Numerical correctness does not establish source-label fidelity or external validity.

The system fits one source page, uses a single fixed seed and a deliberately small architecture. A second manuscript picture and constructed backgrounds are finite, dependent controls. No statistical population confidence, method novelty, decipherment percentage or accepted language is inferred. Rights/allograph policy, independent glyph/background review, broader primary prior art and publication/authorship decisions remain open. No external publication, researcher contact, GPU or Azure resource was needed.

## Next research gates

Inventory exact documentary manuscript groups and external author split assignments before choosing diverse training material. Preserve known-source exposure and author-test closure; do not turn source2into a fresh validation claim. More data should be tied to a frozen source-group evaluation, editorial-policy audit and independently reviewed background/glyph controls. New training needs a registered capacity/budget/null design and a frozen test that requires reliable reading rather than merely beating a weak control. Native final-test exposure stays closed.

## Plain-language explanation

We are checking whether our tools can tell reliable reading from convincing-looking guesses. First we used a known-language practice page, then locked the reader and tested a different manuscript picture. We also scrambled image features and supplied generated backgrounds without writing.

The reader gets much better on its practice page: about21character edits per100reference characters. On the new picture it needs about81and gets no complete line right. Scrambling hurts the practice page a lot and the new picture a little. It learned useful patterns, but they transfer poorly.

It also returns nothing on pure white input, yet invents characters on some strongly shaded or noisy backgrounds. Considering more possible transcripts does not fix that problem and can make it worse. These stress tests are synthetic, so they do not measure normal paper or prove that any Voynich marks mean the guessed letters.

The next step is better separated, more varied known-script data and independent checks of what the image labels actually represent. The reader is still a research tool under evaluation. We have not translated Voynich, identified its language or established new phonetic values.
'''
for a,b in [('to21%','to 21%'),('remains81%','remains 81%'),('about21character edits per100reference characters','about 21 character edits per 100 reference characters'),('about81and','about 81 and'),('one64-unit','one 64-unit'),('30output','30 output'),('8vertical','8 vertical'),('200balanced','200 balanced'),('16,800updates','16,800 updates'),('by35edits','by 35 edits'),('633characters across23development','633 characters across 23 development'),('65lines','65 lines'),('which42meet','which 42 meet'),('all42intoFIT','all 42 into FIT'),('19FIT/23development','19 FIT / 23 development'),('26Voynich','26 Voynich'),('64construction','64 construction'),('16deliberately','16 deliberately'),('52distinct','52 distinct'),('mean191andSD64before','mean 191 and SD 64 before'),('CER<=50%readiness','CER <= 50% readiness')]:text=text.replace(a,b)
P=Path('papers/image_controls/v0.3/manuscript.md');P.parent.mkdir(parents=True,exist_ok=False);P.write_text(text,encoding='utf-8');dump(O/'numeric_cells.json',cells);dump(O/'tables.json',tables);dump(O/'synthesis.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),manuscript=P.as_posix(),sha256=sha(P),numeric_cells=len(cells),tables=len(tables),internal_unpublished=True,new_native_data=False,model_fitted=False,original_papers_unchanged=True));print(dict(numeric_cells=len(cells),tables=len(tables)))
