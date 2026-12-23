from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E322_readable_prose import spacing
reg=load('data/metadata/E322_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
R=Path('results/E322/v1');P=Path('papers/component_cipher_controls/v0.4');assert not R.exists() and not P.exists();R.mkdir(parents=True);P.mkdir(parents=True);rows=[]
for c in reg['claims']:
 obj=load(c['source'])
 for k in c['path']:obj=obj[k]
 if c['operation']=='value':value=obj
 elif c['operation']=='length':value=len(obj)
 elif c['operation']=='count_true':value=sum(r[c['field']] is True for r in obj)
 elif c['operation']=='sum_true':value=sum(obj.values())
 else:raise ValueError(c['operation'])
 assert value==c['expected'];rows.append(dict(**c,value=value,source_sha256=sha(c['source'])))
dump(R/'claims.json',rows);table='| ID | Exact value | Claim and denominator | Sealed input |\n|---|---|---|---|\n'+'\n'.join(f'| {r["id"]} | {r["value"]} | {r["description"]} | [{r["source"]}](../../../{r["source"]}) |' for r in rows)+'\n';(P/'claim_table.md').write_text(table,encoding='utf-8');(R/'claim_table.md').write_text(table,encoding='utf-8');dump(R/'ledger_frozen_before_manuscript.json',dict(claims=len(rows),inherited_claims=193,ledger_sha256=sha(R/'claims.json'),retrospective_not_predictive=True));v={r['key']:r['value'] for r in rows if 'key' in r};s=load('results/E323/v1/summary.json')
paper=f'''# Exact whole-word inference and identifiability limits in unknown-script controls

Internal methods draft v0.4,2026-10-05. Unsubmitted and unpublished. Retrospective synthesis of independently audited development controls; not new scientific predictions. All193earlier bindings and [v0.3](../v0.3/manuscript.md) preserved. [Exact claim ledger](claim_table.md). No Voynich translation, language, key, sound values or cipher family is established. Novelty, human authorship/responsibility, source redistribution permissions and external replication remain unresolved.

## Abstract

Reading an unknownscript requires more than fitting a probability model. We distinguish exact calculation, computational completion, source/key identification and semantic interpretation. For a proper stopped source and a normalized writingchannel, complete wordprobabilities sum all labelled writingpaths. Admissible bounds combining full-output actiontemplates and constrained source maxima preserve exact wordmodes on692controls and finish allfour fixed historicalqueries at the unchanged searchbudget; earlier bounds finishone andtwo. An explicit reversible outputview preserves exactsourceword calculations for2768nonidentity-map controls. Blind two-letter experiments recover12of12observable source/key classes at64trainingoutputs, while coherent source/key aliases remain indistinguishable. Frozen artificialheldout evaluation retains exactnonempty wordlabel ambiguity and bounds any training-derived jointlikelihood gain over its uniformfourclass prior by2bits. These results qualify methods and expose limits; they do not decipher Voynich.

## 1. Model, supplied information and exposure

The source is an ordertwo Unicode wordmodel with additivealpha1/10, BOScontext and properEOS. Each sourceword w has probability pi(w), including its EOSstop. A writingaction emits a literal, consumes1..Bletters while emitting a supplied backgroundunit, or consumes a supplied spellingrule. Its denominator is1+M*min(B,remaining)*epsilon plus ALLavailable spellingrule weights, including rules whose output does not match the observation. Literal/background/rule collisions remain distinct labelledpaths. For output y, original lengths are bounded byB*len(y), because everyaction emits a nonempty unit; no truewordlength is supplied. Evidence Z(y)=sum_w pi(w)q(y|w), and q sums everycomplete writingpath.

Historicalcontrols supply language, literals, units and ruleinventory; they reuse one globally exposed development edition. Repeated pages and adaptive methodselection are not fresh independent confirmation. Native TRAIN/validation/final text exposure and documentaryexclusions remain protected. No native or protectedaggregate enters these studies. Earlier failures, supportomissions/infinite fulldata loss and recoverynegatives remain in the preserved ledger and previouspaper. Modelconditional probabilities are not calibrated translationconfidence.

## 2. Exact wordmode and computational bounds

The most probable word maximizes pi(w)*SUM_paths q(path,w,y). A maximum overindividual labelledpaths can select a differentword. Search expands originalsource prefixes, uses exactrational wordmasses and cuts only bounds strictlybelow the incumbent, preserving plaintext lexicalties. ProperEOS continuation maxima provide an initial sourcebound; firstmatching-action probabilities tighten it. Independent certificates reconstruct every sourceprefix treebranch, terminalword score, frontier, cut and tie. Incomplete work retains a lower/upper interval; it is not zeroprobability or a verifiedanswer.

For the complete-output bound, enumerate everylabelled writingaction template emitting y. Literals/rules impose fixed sourcecharacters; backgroundactions impose wildcards. For a candidateprefix, take the exactsource continuation maximum under these constraints. Divide eachtemplate's numerator by a denominator LOWERbound including everyrule guaranteed by fixedslots, then sum its terms. Every actualword/path term is bounded by its corresponding template. Differenttemplates may maximize at differentwords, so thissum is ONLYan upperbound on one word's jointmass; it is neither evidence nor an actualwordmass. Intersect with the qualifiedfirst-action bound. Positivepartialsum earlyexit is safe only after reaching that otherbound. The independent auditor sums ALLtemplates without the producer shortcut.

E317checks{v['E317_cases']}exactwordmodes,{v['E317_exact_original_terms']}originalterms,{v['E317_labelled_paths']}paths,{v['E317_labelled_templates']}templates,{v['E317_original_prefix_joint_bound_checks']}prefixinequalities,{v['E317_guaranteed_rule_subset_checks']}guaranteed-rule checks and{v['E317_constrained_source_checks']}sourceconstraints. Fixedhistorical searchcompletion improves E313{v['E313_complete']}/4 -> E315{v['E315_complete']}/4 -> E318{v['E318_complete']}/4 at the same500expansion/time/memory caps; E318rescues{v['E318_rescued']}and loses{v['E318_lost']}. These are fourfixed queries, not arbitrarycorpus or generalruntime guarantees. The original failedstudies remain unchanged.

## 3. Nonidentity maps and blind identification

For injective single-codepoint literalmap sigma:A->G, construct a fullpermutation F of A union G suchthat F(sigma(a))=a, complete unuseddomains/ranges deterministically, and keep outsidecharacters identity. Transform only observedoutputs and emittedunits/rules. Sourcecounts, originalwordspellings, inputrule spellings and plaintexttie order remain unchanged. The fullpermutation prevents collisions when source/outputalphabets overlap; both raw/canonical views and inverseprovenance are preserved. E319qualifies{v['E319_mapped_cases']}mappedcases/{v['E319_original_word_terms']}originalterms/{v['E319_labelled_paths']}labelledpaths exactly, including moments. This supports suppliedcandidate maps; it does not infer them.

E320uses twoartificial countprofiles, their coherent a<->b relabellings and two glyphkeys, yielding8labelledhypotheses/fourobservable classes. All shareB2/unitsx,y/epsilon1/5/no spellingrules. EVERYmodel and generator is explicitly conditioned on the same15outputs of length0..3 with its ownnormalizer. This truncated-output design is not unconditioned corpusdensity. Twelve worlds use registeredseeds and exactinteger categoricalsampling. The decoder freezes likelihoods/posteriors before answerreveal; reservedoutputs remain closed until E321's protocol. Correctobservable classrecovery is{v['E320_correct_1']}/12at1output,{v['E320_correct_8']}/12at8 and{v['E320_correct_64']}/12at64. Unique labelledkeys remain{v['E320_unique_labelled_keys']}:coherent sourceletter/key aliases have exactly equal outputlikelihoods. Suppliedfamily recovery is not generalunknown-language identification or semanticletter assignment.

## 4. Frozen heldout wordmixtures and predictions

E321/E323evaluate{v['E323_heldout_outputs']}reserved artificialoutputs after protocolfreeze, with all36trainingposteriors unchanged. The originalE321worker exceeds its300sbudget after33of36checkpointed analyses; separatelyregistered E323finishes remainingthree with additionalCPUbudget, preserving every savedrecord and originalFAIL. This completion is not an unchanged-budget algorithmicrescue. For eachcandidate, K_h(w,y)=pi_h(w)q_h(y|w)/T_h includes the commonfinite-observation design; summing over originalwords matches conditionaloutput probability. Bayesian wordmixtures sum these kernels across candidateweights. Independentraw arithmetic checks{v['E323_candidate_word_terms']}candidatewordterms,{v['E323_word_mixtures']}mixtures and{v['E323_output_bins']}outputbins.

Every nonemptyword has a distinct letter-swapped counterpart with exactlyequal posterior; {v['E323_nonempty_ambiguity_checks']}checks retain these ties and maximumsingle-word posterior<=1/2. Emptyoutput uniquelyimplies emptyword under thischannel. Wordpair probability can be higher but does not assign sourcelettermeanings. No originalwordtargets exist in this experiment, so no wordaccuracy is reported.

Correct hierarchical heldoutjointprediction sums candidate PRODUCT likelihoods weighted by the frozen trainposterior. It differs from the separatelylabelled product of frozen single-output mixtures. At n1/8/64 it improves over uniformjointprediction in{v['E323_improved_1']}/{v['E323_improved_8']}/{v['E323_improved_64']}of12worlds. Evaluationgates overall **{'PASS' if s['joint_evaluation_pass'] else 'FAIL'}**; failedgates/caps remain in the sealed result. Because4pairedaliasclasses have a uniformclassprior, the traininformed jointprediction/uniformjoint ratio is<=4 exactly, or atmost2bits for the ENTIREheldoutdataset. Longer samples do not manufacture unlimitedevidence from reweighting thissame finitefamily. Binary64bits, ifdisplayed, are descriptive; exactratio comparisons decidegates.

## 5. Limitations and research direction

Internal independentarithmetic is not externalreplication or peerreview. No noveltyclaim is made for generic finite-state sums, admissible search or source-relabel symmetry. Exactevidence, a verifiedwordmode and likelihoodgain establish differentfacts from language, key and meaning. Actual Voynichglyphsegmentation/ligatures/homophones/source/writingrules and semanticvalidation remain unresolved. E316also shows a bestsinglemarker word can carry onlyabout5.2%background/2.8%fixed-rule modelmass, using an exactnumerator and approximate evidence without a certified globalrounding bound. No percentage deciphered is inferred.

Next research should expand unknownmap controls and writing-family/source uncertainty with heldoutprediction/refusal tests, explicit nulls and externally justifiedconstraints. Nativeapplication requires separateTRAIN-only registration with documentaryexclusions and preserved witnesses; no soundvalues from plant-name resemblance are adopted. Avoid reopening closed rate/restart/inventory tuninggrids. Publication requires authorship, sourcepermissions, novelty assessment and external peer review; this internaldraft remains unsubmitted.

## Plain-language explanation

**Question.** What separates a working decodingcalculation from reading the manuscript?

**Approach.** Check allpossible smallwords/writingpaths exactly, compare computational improvements at the samebudget, hide keys in artificialtext and retain keys that cannot be distinguished.

**Findings.** Better bounds finish fourhistorical searches that earlier methods could not. Hidden observablepatterns are recovered in12tests, but equivalentletterlabels and ambiguouswords remain. Reserved-text predictions are evaluated without retuning.

**Limitations.** We supply smallsource/key families and writingrules. Exactcalculations and strong fits do not establish Voynichletters, language or meanings; no originalwordaccuracy is measured in the heldoutstudy.

**Next step.** Broaden unknownkey/source tests and use defensible independentconstraints before a registerednative test.
'''
(P/'manuscript.md').write_text(spacing(paper),encoding='utf-8');(P/'readiness.md').write_text('Internal/unsubmitted/unpublished. Arithmetic and document checks only. Novelty, human authorship/responsibility, sourcepermissions, externalreplication and peerreview unresolved. No decipherment or nativeinference. Preserve v0.1/v0.2/v0.3.\n',encoding='utf-8');(P/'audit_status.md').write_text('Pending independent exactclaim/document audit. [Ledger](claim_table.md).\n',encoding='utf-8');dump(R/'summary.json',dict(claims=len(rows),inherited_claims=193,new_claims=len(rows)-193,retrospective_editorial=True,no_new_corpus_analysis=True));print('v0.4 paper drafted with preserved prior bindings')

report=Path('reports/E322_INTERNAL_METHODS_V04_REPORT.md');assert not report.exists();report.write_text(spacing('# E322: internal methods draft v0.4\n\nRetrospective editorial synthesis; '+str(len(rows))+' exactbindings,193inherited. [Manuscript](../papers/component_cipher_controls/v0.4/manuscript.md); [ledger](../papers/component_cipher_controls/v0.4/claim_table.md). Oldeditions/results preserved. Internal/unsubmitted/unpublished; no newcorpusanalysis or decipherment claim. Includes the originalE321timefailure and separatelybudgeted E323completion, suppliedsource/key privileges and exactletter/wordambiguity.\n\n## Plain-language explanation\n\n**Question.** What do the latest computational and hiddenkey tests tell us?\n\n**Approach.** Bind every number to sealedresults and explain computation and interpretation separately.\n\n**Findings.** Better bounds finish allfour fixedhistorical searches; small hiddenkey patterns are recovered, while equivalentletterlabels and ambiguouswords remain.\n\n**Limitations.** These are suppliedfamily controls, not Voynichtranslations or externalpeerreview. The heldoutword evaluation required extraCPUtime after itsoriginalbudget failure.\n\n**Next step.** Broaden source/key/writingfamily controls and obtain defensibleconstraints before a registerednative test.\n'),encoding='utf-8')
