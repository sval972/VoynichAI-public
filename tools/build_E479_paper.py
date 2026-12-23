from pathlib import Path
import sys,time,os,shutil
sys.path.insert(0,str(Path.cwd()))
os.environ['MPLCONFIGDIR']=str(Path.cwd()/'cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E479_preregistration.json');verify_bindings(reg['bindings']);start=time.monotonic()
R=Path('results/E479/v1');P=Path('papers/component_cipher_controls/v0.8')
assert not R.exists() and not P.exists();R.mkdir(parents=True);P.mkdir(parents=True)
old=load('results/E384/v1/claims.json');assert len(old)==936;new=[]
for spec in reg['claims']:
    value=load(spec['source'])
    for key in spec['path']:value=value[key]
    assert value==spec['expected'] and type(value)==type(spec['expected'])
    new.append(dict(**spec,value=value,source_sha256=sha(spec['source'])))
shutil.copyfile('results/E384/v1/claims.json',P/'inherited_claims_v07.json')
assert sha(P/'inherited_claims_v07.json')==sha('results/E384/v1/claims.json')
dump(R/'new_claims.json',new);dump(R/'claims.json',old+new)
dump(R/'ledger_bound_before_prose.json',dict(inherited=936,new=len(new),
 claims_sha256=sha(R/'claims.json'),retrospective_known_outcomes=True))
table=Path('papers/component_cipher_controls/v0.7/claim_table.md').read_text(encoding='utf8')
table+=''.join('| '+v['id']+' | '+str(v['value'])+' | '+v['description']+' | ['+
               v['source']+'](../../../'+v['source']+') |\n' for v in new)
(P/'claim_table.md').write_text(table,encoding='utf8')
by={v['id']:v for v in new}
def c(cid):
    value=by[cid]['value'];display=f'{value:.6f}' if type(value) is float else str(value)
    return display+' ('+cid+')'
m=f'''# Identifiability and confidence limits in unknown-script inference

Internal methods addendum v0.8, 12 October 2026. Unsubmitted and unpublished. Focused retrospective extension of [v0.7](../v0.7/manuscript.md), preserving all 936 inherited claim definitions and their original evidence scope. [Exact claim table](claim_table.md). No decipherment, language, key, sounds or meanings of Voynich are established.

## Abstract

A candidate system can fit supplied word clues yet fail to determine a key or predict additional words. We extend the project's controlled inference work from literal character mappings to injective nonempty string expansions. Twelve known-source document/unit-view systems use exact supplied cribs. Four simple character systems recover a unique correct key; compound-unit systems remain ambiguous or censored. On already exposed TRAIN continuation queries, fifty-three wrong readings are unanimous among the returned keys of a truncated search. This is false candidate-list agreement, not a measured manuscript error rate. A separate zero-update known-script reader fails its agreement threshold against provisional native transliterations, despite passing blank and mismatched-label controls. Numerical correctness, within-source agreement and apparent consensus therefore remain distinct from independently grounded physical units and meanings.

## 1. Scope and relationship to earlier evidence

The previous edition retains all source/key aliases, near-null refusal limits, missing-word false uniqueness, fixed native lexical failures, image-component losses and unresolved picture/inscription bindings. This addendum does not repair them, replace their protocols or claim a second global archive scan. E383's archive audit remains separately dated; current checks freshly verify selected new inputs and link earlier immutable results.

E468 stored engineering views of known reference text: literal codepoints, a base with following marks, and a restricted Devanagari virama-joining operator. These are encoding controls, not complete orthographic-syllable parsers, period paleography or physical glyph truth. The supplied-key round trip in E468 is distinct from the actual key inference in E475.

The four modern reference translations are related text witnesses. Word selection is bounded and source ordered, with duplicates retained. Different views can select different eligible words. No comparison here isolates unit representation, establishes independent language samples or ranks historical languages. Native protected text and final evaluation remain closed under the original exposure log.

## 2. Actual inference from exact word clues

An opaque integer unit maps to one nonempty literal substring of at most sixteen codepoints; different units have distinct expansions. All occurrences share the same expansion. The solver receives aligned exact word cribs, not the true key. Ascending expansion lengths and source word order define its search. Node and candidate-count caps are conservative: reaching either cap marks CENSORED, even if one returned key looks convincing.

There are {c('C937')} systems and {c('C938')} cases, including correct cribs, cyclically rotated cribs and deliberate exclusion of one true expansion. Across the batch, {c('C939')} searches complete and {c('C940')} are censored. The actual key appears in {c('C941')} correct-case returned lists, while {c('C942')} correct systems have a proved unique key. These are the four codepoint systems. The Sanskrit base/mark system has multiple complete keys; all other compound systems are censored.

No unique wrong key appears in this rotated-crib corpus batch: {c('C943')}. The corresponding missing-expansion unique-key count is {c('C944')}. These zero observations do not establish a guarantee; a separately exhaustive fixture demonstrates a unique key for wrong exact cribs. The missing-answer cases include eight complete and four censored searches, as corrected in the preserved E475 report edition v2.

The independently implemented iterative stack reproduces {c('C955')} search nodes and validates {c('C956')} returned keys. Agreement between recursive and iterative algorithms qualifies the specified model and cap accounting. It is not external linguistic replication or evidence that the true manuscript mechanism lies in this family.

## 3. Candidate-list agreement beyond the supplied clues

Keep every inferred key and query every subsequent eligible word. A unit unseen in the clues causes abstention rather than an invented expansion. Multiple returned readings prove ambiguity. One reading from a complete key list is model-unique; one reading from a truncated list is only uncertified partial-list unanimity.

| Query class | Count |
|---|---:|
| All eligible continuation word/view queries | {c('C945')} |
| Unseen-unit abstentions | {c('C946')} |
| Complete model-unique readings | {c('C947')} |
| Proved ambiguous readings | {c('C948')} |
| Covered words with no returned keys | {c('C949')} |
| Uncertified partial-list unanimity | {c('C950')} |
| Wrong partial-list unanimous readings | {c('C951')} |

All {c('C952')} complete model-unique readings equal known truth. This follows within these controls because every complete correct-crib list contains the feasible true key; it is not a native decoder accuracy estimate. Candidate-key ambiguity can persist while a particular word's reading is unique.

The {c('C951')} wrong unanimous readings occur among {c('C950')} partial-list unanimous predictions, about 10.2% in this reused controlled population. Their agreement does not include the unreturned correct key. A search that has returned zero keys can likewise remain compatible with a valid answer. These effects prevent interpreting candidate-list votes or an incomplete zero count as semantic confidence or language exclusion.

Fixed cyclic wrong-target controls retain {c('C953')} exact hits caused by identical neighboring query words. Repeated words, translations and unit views are not independent trials; no confidence intervals or manuscript error probabilities are assigned. The audit directly reconstructs {c('C954')} key/word predictions. This is already exposed TRAIN continuation, not pristine validation.

![Continuation categories and the wrong readings hidden inside partial-list unanimity](figures/continuation_consensus.png)

Figure 1. Left: all saved continuation-query categories, with every query retained. Right: the partial-unanimity subset, separating correct and wrong literal readings. The two panels have different denominators. Counts describe known-source controls only; they are not native rates or language rankings.

## 4. Native label availability and failed reader transfer

The fixed annotation source supplies {c('C959')} proposed token labels; {c('C960')} duplicate entries agree internally. Its documentation attributes edited EVA ancestry and separately identifies interpretive glosses. This is not independent witness confirmation or a verified edit history. The interpretive gloss layer is not used in these experiments.

All {c('C961')} broad baseline contexts are geometrically in support. Their {c('C962')} sampled pixels are independently reconstructed. That verifies calculated image sampling, not physical word boundaries, source direction, glyph completeness or correct typed labels. Shared height can include neighboring writing and decoration. Earlier frame-fit refusals remain unchanged.

The established known-script CATMuS reader is applied with unchanged weights, codec and preprocessing. It makes {c('C963')} literal edits against {c('C964')} provisional typed characters: ratio {c('C965')}, approximately79.8%. Exact full-label agreement occurs in {c('C966')} case. Mismatched labels yield {c('C967')} edits. White and median backgrounds each have {c('C968')} and {c('C969')} empty outputs, respectively.

The raw-context transfer usefulness gate is {c('C970')}. Blank-control success and better agreement than mismatched labels do not rescue poor native agreement. Failure can reflect model, notation, context boundaries and material differences; it is not a language or cipher-family rejection. The independent audit replays {c('C971')} native/control recognition cases exactly. No model training, native phonetic key or translation follows.

## 5. Other bounded clues and remaining research

The fixed page-affix model for peripheral labels has minimum {c('C957')} shared literal values; all {c('C958')} affix combinations were independently enumerated. This closes only a small fixed-value compound model, not calendars, central month captions, variable descriptions or general picture-based anchors.

The user's Indic joining/style hypothesis remains untested because the bounded catalog route did not admit period/script/image comparators under its original rules. Metadata readiness failure is not a broad script refutation. The Hebrew, Juniper, final-form and illustration-name clues likewise remain unconfirmed. Modern encoding groups, source labels and visual resemblance cannot select a historical language.

Next obtain independently constrained physical units and picture/inscription relations, improve source comparability, and require genuinely new reading predictions under a specified mechanism. Report complete versus censored search, unseen-unit coverage, alternative keys and alternative readings. Preserve failure rather than expanding word-specific edits or image settings to create a favorable fit.

## Plain-language explanation

**Question.** How do we tell a convincing-looking decoding result from a reliable one?

**Approach.** We hide keys in known texts, give a few exact word clues, keep every possible key and test additional words. Separately, we check whether an existing handwriting reader agrees with provisional manuscript labels.

**Findings.** Simple keys can be recovered, but joined units leave many possibilities. An incomplete list of keys can agree unanimously on a wrong word. The existing reader also performs poorly on the manuscript contexts, despite clean blank controls.

**Limitations.** These results concern controlled inference and provisional readings. They do not decipher Voynich, identify its language or prove that a picture supplies a word's meaning. More clues can still leave units uncovered.

**Next step.** Seek stronger physical and semantic anchors, then require predictions beyond the examples used to construct a key. Keep uncertainty visible.

Internal, unsubmitted and unpublished. Human authorship/responsibility, novelty, source redistribution, external review and blind paleographic replication remain unresolved. This editorial build performs no new corpus aggregation, source-pixel inspection, model inference, protected evaluation, publication or researcher contact.
'''
(P/'manuscript.md').write_text(m,encoding='utf8')
(P/'readiness.md').write_text('Internal addendum, unsubmitted and unpublished. Independent new-claim/figure audit pending. No native reading, language, sounds or meanings established. Human responsibility, authorship, novelty and external review unresolved.\n',encoding='utf8')
(P/'audit_status.md').write_text('Pending internal new-claim, inherited-definition, figure and display audit.\n',encoding='utf8')
figdir=P/'figures';figdir.mkdir()
labels=['Unseen unit: abstain','Complete unique reading','Partial-list unanimity','Proved ambiguity','No returned keys']
ids=['C946','C947','C950','C948','C949'];counts=[by[i]['value'] for i in ids]
data=dict(category_claim_ids=ids,category_labels=labels,category_counts=counts,
          all_query_claim_id='C945',all_queries=by['C945']['value'],
          partial_denominator_claim_id='C950',partial_denominator=by['C950']['value'],
          partial_wrong_claim_id='C951',partial_wrong=by['C951']['value'],
          partial_correct=by['C950']['value']-by['C951']['value'],
          reused_TRAIN_not_independent_native_rates=True)
dump(figdir/'continuation_consensus_data.json',data)
plt.rcParams.update({'font.size':11,'svg.hashsalt':'E479_v08'})
fig,axes=plt.subplots(1,2,figsize=(13.2,6.6),gridspec_kw={'width_ratios':[2,1]})
colors=['#a5adb8','#247d7d','#d8a441','#697cc5','#c3c8cf']
axes[0].barh(range(5),counts,color=colors)
axes[0].set_yticks(range(5),labels);axes[0].invert_yaxis();axes[0].set_xlim(0,8600)
for i,value in enumerate(counts):axes[0].text(value+100,i,str(value),va='center')
axes[0].set_xlabel('Queries (9,807 total)');axes[0].set_title('All continuation-query outcomes')
correct,wrong=data['partial_correct'],data['partial_wrong']
axes[1].bar([0],[correct],color='#247d7d',label='Correct reading')
axes[1].bar([0],[wrong],bottom=[correct],color='#b9475d',label='Wrong reading')
axes[1].text(0,correct/2,str(correct),ha='center',va='center',color='white',fontsize=15)
axes[1].text(0,correct+wrong/2,str(wrong),ha='center',va='center',color='white',fontsize=13)
axes[1].set_xticks([0],['Partial-list\nunanimity']);axes[1].set_ylim(0,600)
axes[1].set_ylabel('Queries (520 in this subset)');axes[1].set_title('Agreement can be wrong')
axes[1].legend(loc='upper right',fontsize=10)
for ax in axes:ax.grid(axis='x' if ax is axes[0] else 'y',alpha=.2);ax.set_axisbelow(True)
fig.suptitle('Incomplete candidate lists can conceal the correct reading',fontsize=15)
fig.text(.5,.035,'Known-source TRAIN continuation controls; repeated words and unit views are not independent manuscript evidence.',ha='center',fontsize=10)
fig.tight_layout(rect=[0,.08,1,.93]);fig.savefig(figdir/'continuation_consensus.png',dpi=150)
fig.savefig(figdir/'continuation_consensus.svg',metadata={'Date':None});plt.close(fig)
report='reports/E479_INTERNAL_METHODS_V08_REPORT.md'
Path(report).write_text('''# E479 — Internal methods addendum v0.8

This focused, unpublished addendum explains actual compound-unit key inference, false agreement in truncated candidate lists, unseen-unit abstention and failed native reader transfer. Every added numeric claim is bound to completed source outputs; all936previous claim definitions and original editions are preserved. This is retrospective synthesis, not a new experiment or external review.

The clearest new finding is53wrong unanimous continuation readings among520partial-list unanimous predictions. Complete search and new-word prediction remain essential checks. The manuscript's language, key, sounds and meanings remain unknown. No publication or researcher contact occurs.

## Plain-language explanation

**Question.** What did this research round teach us about recognizing a credible decoding?

**Approach.** The paper connects known-answer experiments and the fixed native image test, preserving failed results and exact counts.

**Findings.** Several possible keys can agree on a wrong reading if the right key has not been found. The established reader also fails the provisional native-label accuracy threshold.

**Limitations.** This is a methods result, not a decipherment. The word clues were supplied, the continuation words were already exposed TRAIN material, and native labels remain weak.

**Next step.** Finish the internal claim/figure audit, then continue seeking independently grounded units and picture/text anchors.

[Manuscript](../papers/component_cipher_controls/v0.8/manuscript.md), [claim ledger](../papers/component_cipher_controls/v0.8/claim_table.md).
''',encoding='utf8')
assert time.monotonic()-start<300
dump(R/'summary.json',dict(status='draft_complete',inherited_claims=936,new_claims=len(new),
 total_claims=936+len(new),new_figure_categories=5,no_new_corpus_analysis_or_model_inference=True,
 internal_unsubmitted_unpublished=True,body_seconds=time.monotonic()-start))
print(load(R/'summary.json'))
