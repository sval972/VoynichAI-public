from pathlib import Path
import sys,os,time,shutil
sys.path.insert(0,str(Path.cwd()))
os.environ['MPLCONFIGDIR']=str(Path.cwd()/'cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import Counter
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E508_preregistration.json');verify_bindings(p['bindings']);start=time.monotonic();o=Path('results/E508/v1');paper=Path('papers/component_cipher_controls/v0.9');o.mkdir(parents=True,exist_ok=False);paper.mkdir(parents=True,exist_ok=False);new=[]
for spec in p['claims']:
 v=load(spec['source'])
 for key in spec['path']:v=v[key]
 op=spec['operation'];v=v if op=='value' else len(v) if op=='length' else min(v) if op=='minimum' else max(v) if op=='maximum' else v+1 if op=='add_one' else None
 assert v==spec['expected'] and type(v)==type(spec['expected']);new.append(dict(**spec,value=v,source_sha256=sha(spec['source'])))
old=load('results/E479/v1/claims.json');assert len(old)==971;shutil.copyfile('results/E479/v1/claims.json',paper/'inherited_claims_v08.json');dump(o/'new_claims.json',new);dump(o/'claims.json',old+new);dump(o/'ledger_bound_before_prose.json',dict(inherited=971,new=len(new),claims_sha256=sha(o/'claims.json'),retrospective=True));by={r['id']:r for r in new}
def c(cid):return str(by[cid]['value'])+' ('+cid+')'
table=Path('papers/component_cipher_controls/v0.8/claim_table.md').read_text(encoding='utf8');table+=''.join('| '+r['id']+' | '+str(r['value'])+' | '+r['description']+' | ['+r['source']+'](../../../'+r['source']+') |\n' for r in new);(paper/'claim_table.md').write_text(table,encoding='utf8')
m=f'''# Dictionary compatibility does not identify a reading

Internal methods addendum v0.9, 13 October2026 America/Chicago. Unsubmitted and unpublished. Retrospective extension of [v0.8](../v0.8/manuscript.md); all971inherited claim definitions/previous editions unchanged. [Exact claim table](claim_table.md). No decipherment, language, key, sounds or meanings of Voynich established.

## Abstract

A search can satisfy every dictionary constraint while returning only wrong keys and almost entirely correct word readings. In an already exposed known-source control, sound forward pruning makes whole-source inference tractable. The truncated returned list contains many distinct wrong readings, including wrong words unanimous in the list. A separate exhaustive exchange of actual key values preserves the entire target alphabet and dictionary membership while changing readings. Dictionary compatibility, partial-list agreement and even the actual alphabet therefore do not identify intended text in this example. A separately registered native experiment completely excludes one fixed injective constant-string family under limited vocabularies and transcription conventions, without identifying a language. Source-image diagnostics likewise separate numerical correctness from physical stroke identity.

## Model and scope

Let U be a fixed set of opaque units, V a finite literal vocabulary, and L a maximum expansion length. The compatible family contains injective functions f from U to nonempty strings of at most L Unicode codepoints such that concatenating f over every whole encoded word gives a member of V. Unit repetition is consistent everywhere; word order, tokenization, source versions and uncertainty are retained. This is a model definition, not certified physical glyph or phonetic truth. Source-defined routes and whole-unit direction alternatives remain explicit.

Reaching a node, word, forward-predicate or key cap marks CENSORED, even when no keys or just one key are returned. Complete zero excludes only this exact model/domain. Multiple key values may generate one reading, or different readings; those are separate identifiability questions. Positive relaxation ignores unknown repeated-unit ties/collisions and cannot certify a shared completion. Only complete negatives safely prune.

## Whole known-source inference

The modern known Sanskrit reference under the preserved base/mark engineering view has {c('C972')} whole word occurrences, {c('C973')} literal dictionary entries and {c('C976')} opaque unit types. It is a related modern reference translation, not medieval paleography or an independent native sample. No semantic readings are inferred for Voynich from this source.

Earlier searches of the same complete source were censored with zero keys. Qualified forward checking then returns {c('C974')} full compatible keys, but actual-key membership in the truncated list is {c('C975')}. All returned keys are wrong; nevertheless each reproduces between {c('C977')} and {c('C978')} of the known actual words. Actual-key feasibility under the same dictionary is {c('C979')}. Every returned word belongs to the literal vocabulary, while compatibility alone cannot choose intended word identity.

The returned keys have {c('C980')} distinct whole reading vectors. Partial-list unanimous positions number {c('C981')}, including {c('C982')} wrong words. This is not consensus over the complete compatible family, a calibrated error probability or manuscript accuracy. The predicted singleton one-unit mechanism has {c('C983')} witnesses and fails; that proposed explanation is not promoted. Adding the separately known feasible actual reading proves at least {c('C984')} distinct compatible readings. This is a lower bound, not exhaustive enumeration; the true key was supplied only for audit, never the search.

![Wrong compatible keys and false partial-list agreement](figures/dictionary_identifiability.png)

Figure. Left counts returned keys by exact actual-word agreement; right counts known word positions by partial-list agreement. Denominators are different: returned keys versus word positions. Every returned key is wrong. Repeated words, unit views and related translations are not independent trials. These are already exposed known TRAIN controls, not native rates.

## An actual-alphabet-preserving countermodel

Every unordered pair of actual key values is exchanged once: {c('C985')} pairs. Exactly {c('C986')} nontrivial exchange still satisfies all whole-word dictionary constraints. It changes {c('C987')} word positions while preserving the entire actual target alphabet, injectivity, nonempty expansion bounds and the unweighted whole-key CP cost {c('C988')}. Weighted decoded-text CP length changes by {c('C989')}, explicitly not invariant.

This is oracle-informed, not a recovered key. It proves nonuniqueness under this specified domain, even with the actual alphabet; it does not show that all grammar, frequency or contextual priors are invariant. Independent contextual/orthographic evidence may distinguish alternatives, but is not demonstrated here. Boundary-shift and wrong-anchor mechanisms in earlier editions remain separate preserved controls.

## Conditional native family closure

The fixed native matrix has {c('C990')} distinct computations and {c('C991')} separately retained source-table cells. Both exact tables give the same alternatives on the selected strings and are dependent, not independent manuscript samples. All source-permitted route combinations, both whole-unit directions and unchanged limited vocabulary views require all whole selected words jointly. Literal source units are conventions, not certified writing components.

The original bounded matrix gives {c('C992')} complete zeros and {c('C993')} censored zeros. An exhaustive shared-word core inventory, necessary all-word gates and the separately qualified seeded solver then cover {c('C994')} consistent extensions. All {c('C995')} full model inputs complete with zero keys, resolving {c('C996')} formerly censored cases without revising their original experiment status. Independent recursive seeded replay checks {c('C997')} nodes exactly; its relaxation predicate is shared and prior qualified, not an entirely independent cryptanalytic method.

The total seeded budget is larger than the original matrix budget; no fair same-budget speed claim. This excludes only the exact finite vocabularies/routes/directions/nonempty injective constant-string combination. It does not exclude a language, other vocabulary, allographic/noninjective/state-dependent writing, abbreviations or other physical units. No language ranking from fit counts, no sound assignments or translation. Do not expand this closed branch until an attractive word match appears.

## Physical features and remaining evidence

The Indic upper-joining hypothesis has dated/catalog-labeled historical prototypes and a European control, but remains untested as a native composition mechanism. A first fixed known TRAIN whole line receives {c('C1001')} primed visual inspection, with upper strokes and irregular black exterior. Character attachment and semantic role unknown. The source-only diagnostic independently checks {c('C998')} pixels. At one frozen threshold, raw longest dark run changes {c('C999')}→{c('C1000')} under conditional exactzero edge exclusion. That exclusion also deletes legitimate boundary writing in an adversarial fixture; it is not certified background. Whole-page/line roles and physical scales are unmatched. A source-wide dark-run index is not ready evidence of a script or word headline.

These failures motivate independently grounded body/attachment geometry, contextual relations and illustration/inscription ownership. Peripheral fixed-value failures do not refute central month captions, calendars or general name hypotheses. Hebrew/Juniper/final-form clues remain unconfirmed. The failed raw-context reader transfer in the previous edition remains closed, with weak annotations distinct from ground truth. Protected native evaluation and final known-source evaluation remain closed under their original logs.

## Reproducibility and limits

Every new displayed count is bound to saved outcomes and operations before prose. Inherited definitions copied unchanged; selected new inputs freshly checked, no new global historical byte audit claimed. Control-flow and pixel methods independently replay specified computations but share disclosed primitives/codecs. Internal checking is not external replication, novelty review or peer review. Original failures, caps, wrong expectations and corrected explanatory editions remain preserved. No new corpus aggregation, protected evaluation, model inference, native/source image view, publication or researcher contact in this editorial build.

## Plain-language explanation

**Question.** How can a key look almost perfect and still be wrong?

**Approach.** We hid a known text behind a key, searched for keys whose words all belonged to its dictionary, and compared the results with the real text. Separately, we completed a fixed six-word manuscript test and checked a proposed image measurement.

**Findings.** Many wrong keys read almost every known word correctly; they can even agree on the same wrong words. One exchange preserves the real alphabet while changing words. The fixed manuscript model has no fit, and image boundaries can imitate a long writing stroke.

**Limitations.** This does not decipher Voynich or determine its language. Our models, dictionary coverage and physical writing units remain assumptions. Numerical agreement does not prove a meaning or a stroke's role.

**Next step.** Seek independent contextual and visual constraints, then require predictions beyond the examples used to build a key. Keep alternative readings and uncertainty visible.

Internal, unsubmitted and unpublished. Human authorship/responsibility, novelty, source redistribution and external review unresolved.
'''
(paper/'manuscript.md').write_text(m,encoding='utf8');(paper/'readiness.md').write_text('Internal retrospective draft, audit pending; unpublished/unsubmitted. No native key/language/translation. Human responsibility/novelty/external review unresolved.\n',encoding='utf8')
figdir=paper/'figures';figdir.mkdir();source=load('results/E498/v1/summary.json')['case_rows'][0]['word_reconstruction_exact_counts'];counts=Counter(source);positions=dict(unanimous_correct=by['C981']['value']-by['C982']['value'],unanimous_wrong=by['C982']['value'],variable=by['C972']['value']-by['C981']['value']);data=dict(key_word_agreement_counts={str(k):counts[k] for k in sorted(counts)},returned_key_denominator=len(source),known_word_denominator=by['C972']['value'],positions=positions,all_returned_keys_wrong=True,reused_known_TRAIN_not_native_accuracy=True);dump(figdir/'dictionary_identifiability_data.json',data)
plt.rcParams.update({'font.size':11,'svg.hashsalt':'E508_v09'});fig,axes=plt.subplots(1,2,figsize=(12,6));x=sorted(counts);axes[0].bar([str(v) for v in x],[counts[v] for v in x],color='#b9475d');axes[0].set_xlabel('Exact actual words per key (718 possible)');axes[0].set_ylabel('Returned keys (80 total)');axes[0].set_title('Every returned key is wrong')
for i,v in enumerate(x):axes[0].text(i,counts[v]+.5,str(counts[v]),ha='center')
labels=['Correct unanimous','Wrong unanimous','Variable'];vals=list(positions.values());axes[1].barh(range(3),vals,color=['#247d7d','#b9475d','#697cc5']);axes[1].set_yticks(range(3),labels);axes[1].invert_yaxis();axes[1].set_xlim(0,800);axes[1].set_xlabel('Known word positions (718 total)');axes[1].set_title('Partial-list agreement can be wrong')
for i,v in enumerate(vals):axes[1].text(v+8,i,str(v),va='center')
fig.suptitle('Dictionary compatibility and near-complete agreement do not identify a reading',fontsize=13);fig.text(.5,.025,'Known-source TRAIN controls; different denominators, dependent word positions. No native accuracy or language ranking.',ha='center',fontsize=9);fig.tight_layout(rect=[0,.08,1,.93]);fig.savefig(figdir/'dictionary_identifiability.png',dpi=150);fig.savefig(figdir/'dictionary_identifiability.svg',metadata={'Date':None});plt.close(fig)
dump(o/'summary.json',dict(status='draft_complete',inherited_claims=971,new_claims=len(new),total_claims=971+len(new),generated_figures=1,body_seconds=time.monotonic()-start,unpublished=True));assert time.monotonic()-start<300
