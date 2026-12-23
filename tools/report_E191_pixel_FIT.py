from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E191/v1');v=load(O/'validation.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E191_pixel_FIT_learning.py');s=load(O/'summary.json');metrics=load(O/'metrics.json');macro=load(O/'macro_metrics.json');bg=load(O/'background_totals.json');p=Path('reports/E191_HISTORICAL_PIXEL_FIT_REPORT.md');assert not p.exists();t='''# E191 — Pixel practice reader improves; overall readiness still fails

2026-10-04. Adaptive known-script FIT practice, no unseen-source or native evaluation.

## Question and frozen comparison

Following the invented-symbol geometry result, E191 compared fresh coarse and pixel readers using the same176existing labelled practice lines from four historical known-script FIT sources. Original92lines and84added literal-punctuation lines, boxes, masks,32classes and raw JPEG/XML inputs remain unchanged. Each line has original/shrink/expand views; original coarse values match E172. Width coverage rotates by a fixed round schedule. No CAL/FINAL/unselected/author-test/native/validation/test material was acquired or used for selection.

Four arms paired_coarse,mispaired_coarse,paired_pixel,mispaired_pixel share equalized parameter budgets7697/7696 and paired/mispaired architecture-specific starting states, seed191003. Incorrect labels are frozen feasible distinct-line donors within each source. Each reader completes38,400updates/600rounds;153,600total, matched generated empty-image practice, fixedAdam.001, GPUfloat32 forward/backprop and CPUdoubleCTC. There is no language model, recurrence, pretrained weight or checkpoint selection. Endpoint scores use correct literal labels for all arms, including wrong-label controls. Labels remain documentary annotations; verification does not establish physical glyph truth.

## Complete source endpoint results

CER counts insertions/deletions/substitutions per reference codepoint; exact lines require the complete sequence correct.

| Arm | Decoder | Source | Lines | Reference codepoints | Edit errors | CER % | Exact lines |
|---|---|---|---:|---:|---:|---:|---:|
''';expected=[]
for z in metrics:
 if not z['role'].startswith('fit'):continue
 a=[z['arm'],z['mode'],z['role'],str(z['lines']),str(z['target_codepoints']),str(z['edit_errors']),f"{100*z['CER']:.6f}",str(z['exact_lines'])];expected.append(a);t+='| '+' | '.join(a)+' |\n'
t+='''
## Equal-source means and generated backgrounds

| Arm | Decoder | Equal-source CER % | Nonempty generated-background outputs outof80 | Decoded background codepoints |
|---|---|---:|---:|---:|
''';expectedmacro=[]
for z in macro:
 b=next(x for x in bg if (x['arm'],x['mode'])==(z['arm'],z['mode']));a=[z['arm'],z['mode'],f"{100*z['source_macro_CER']:.6f}",str(b['nonempty_outputs']),str(b['decoded_codepoints'])];expectedmacro.append(a);t+='| '+' | '.join(a)+' |\n'
t+='''
The primary correspondence predicate PASS: both paired beam readers have strictly lower CER than their own wrong-label controls on every source. Source-fit FAIL: both paired readers do not reach at most50%CER on every source. Strict generated-background refusal FAIL: pairedpixel produces text on3/80greedy and5/80beam cases; pairedcoarse gives0/80for both. Joint engineering readiness therefore FAIL. All backgrounds are reused generated cases, not natural blank paper; E175's zero qualified natural-blank denominator remains unresolved.

The pairedpixel beam equal-source error rate is42.300903%, compared with pairedcoarse65.669670%. Earlier E172 beam rates were46.4985%coarse and46.5907%fine. Pixel's lower error than those earlier readers is descriptive: architecture, parameter budget, initialization, learning rate, GPU float arithmetic/backend, memory-layout contract and width coverage change together. This is not an isolated pixel or augmentation causal effect. Coarse's worse result is retained; no rate or architecture winner was selected on CAL.

**Observation:** local pixel training learns more useful correspondence than its deliberately mismatched labels and yields a modestly improved practice endpoint relative to the earlier fine reader. **Inference:** direct image features remain a useful engineering path. **Unresolved:** background false text, accuracy on every practice source, physical annotation fidelity, unseen handwriting and Voynich glyph units. Nothing here assigns sounds to Voynich or supports a language/cipher family.

## Independent verification and resources

All45scientific fixtures pass. Independent raw-source/view/sampling reconstruction verifies176literal targets,528views,176unchanged original feature arrays and19,200generated training rasters. A separately written functional execution replays all153,600update records and31full parameter/Adam checkpoints bit-exactly. All1,024endpoint emissions match exactly. All2,048decodes,4,096independent CTC graph probabilities, complete beam probability lowerbounds,48source/background metrics,64original/added subset metrics and8macros/background totals are verified. Torch primitives/Adam/seed initialization and the qualified beam recursion are shared; graph probability calculations and orchestration are separate, not a second autograd or beam library.

Training finished in about937seconds; the guarded training plus decoding worker finished in about1,559seconds. Independent verification includes a complete replay and fixed decodes. All guarded workers record no new storage faults. Raw/runtime/source hashes remain preserved, no Azure resources or new source acquisition. Source views, every update and checkpoint, fixed outputs and all controls remain available for later registered diagnostics, not retrospective endpoint selection.

## Plain-language explanation

**Question.** Does reading directly from image pixels help on real historical handwriting after practicing on different widths?

**Approach.** Two kinds of reader practiced on existing known-script images. For each, an otherwise matching reader was deliberately given labels from the wrong line. We kept all four results and tested both text reading and returning no text on generated backgrounds.

**Findings.** Correct labels helped both kinds of reader on every practice source. The pixel reader made about42errors per100reference characters on average, better than the earlier fine reader's roughly47; insertions are included in that count. But source-by-source accuracy and strict background refusal still failed. The coarse reader became worse under this particular set of changes.

**Limits.** These are practice images whose labels were available during training. Better practice scores do not show reliable reading of unseen handwriting, and certainly do not decipher Voynich. Some generated backgrounds still trigger invented text; actual blank-paper performance is unknown.

**Next step.** Retain this endpoint and register a bounded diagnosis of errors/character support and background failures using only existing FIT outputs. Prioritize whether the literal annotations and image geometry support the intended glyph distinctions before another long training run or any unseen-source/native transfer. Continue the separate language/source and manuscript-structure research lanes as well.

[Protocol](../experiments/E191_pixel_FIT_protocol_v1.md), [full source/background metrics](../results/E191/v1/metrics.json), [original/added subsets](../results/E191/v1/subset_metrics.json), [all predictions](../results/E191/v1/summary.json), [validation](../results/E191/v1/validation.json), [earlier reader](E172_BALANCED_FIT_REPORT.md).
'''
# The earlier report's actual project name is located without changing any sealed source.
links=re.findall(r'\]\(([^)]+)\)',t)
for link in links:
 if '://' not in link and not (p.parent/link).exists():
  if link=='E172_BALANCED_FIT_REPORT.md':
   matches=list(Path('reports').glob('E172*.md'));assert len(matches)==1;t=t.replace('(E172_BALANCED_FIT_REPORT.md)','('+matches[0].name+')')
  else:raise AssertionError(link)
source_rows=[[x.strip() for x in line.split('|')[1:-1]] for line in t.splitlines() if line.startswith('| ') and line.split('|')[1].strip() in ('paired_coarse','mispaired_coarse','paired_pixel','mispaired_pixel')];assert source_rows==expected+expectedmacro and len(expected)==32 and len(expectedmacro)==8;assert s['primary_correspondence_pass'] and not s['source_fit_pass'] and not s['generated_background_refusal_pass'] and not s['joint_engineering_pass'];p.write_text(t,encoding='utf8');dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),source_table_rows=32,macro_background_table_rows=8,numeric_cells_checked=184,all_failed_predicates_retained=True,plain_language=True))

