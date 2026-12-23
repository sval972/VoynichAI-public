"""E200 new internal edition, only sealed aggregate evidence."""
from pathlib import Path
import sys,json,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E200/v1');P=Path('papers/language_fingerprints/v0.3');r=load('data/metadata/E200_preregistration.json');assert not (P/'manuscript.md').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];P.mkdir(parents=True,exist_ok=True);(P/'figures').mkdir(exist_ok=True);oldpath=Path('papers/language_fingerprints/v0.2/manuscript.md');old=oldpath.read_text(encoding='utf8');text=old.replace('# Anagram-invariant language proximity: what a controlled Voynich-methods pilot can establish','# Language proximity under rejection and representation constraints: a controlled Voynich-methods study',1).replace('Internal research note v0.2 | VoynichAI | 22 September 2026','Internal research note v0.3 | VoynichAI | 4 October 2026',1)
a=text.index('## Abstract');b=text.index('<!-- pagebreak -->',a)
text=text[:a]+'''## Abstract

An alphabet-invariant proximity score is conditional on representation and is weaker evidence than an identified language or translation. We retain earlier exact-sort exception bounds and four-language replacement controls, and add a recovered historical SeedLing archive with 388 files and 360 literal base IDs. The original fixed pattern metric identifies 329/388 source IDs on a separately frozen query role, versus 271/388 for length alone; positive repetition information beyond length is therefore source-dependent. All six shared-distance known/absent acceptance gates still fail. A reference-only controlled terminal-allograph experiment then identifies 321/388 ordinary queries,125/388 with five prefix-selected terminal splits, and76/388 when all endings are split while references remain ordinary. Matching the transformations on both sides restores 311/388 and 297/388 respectively; length-only results remain 241/388 throughout. These experiments establish finite-source ranking signal, failed rejection and representation dependence without an exact 2016 replication, native alphabet, manuscript language or semantic reading.

## Plain-language explanation

A good resemblance score can guess a known source yet still choose misleading alternatives when the right source is missing. Our recovered-source experiment recognizes 329 of 388 cases using repeated-letter patterns, more than the 271 found using wordlength alone. That is a useful positive result, but every tested rule for accepting known sources while rejecting absent ones fails.

Special ending shapes matter too. We changed only the symbols used at word endings and preserved every wordlength. A second test falls from 321 correct cases to 76 when queries have these special forms but references do not. Applying the same rule to references recovers 297 cases. The two tests use different query divisions, so their counts are not before/after measurements of one evaluation set.

This helps interpret the Hebrew clue: ending-only symbols can be made in any language, and a statistical comparison needs a justified representation. We have not translated a Voynich sentence or established its language. Next we need independently supported physical/historical encoding rules and predictions that survive correct and misleading controls; another favorable score alone is insufficient.

'''+text[b:]
ledger=[]
def evidence(label,path,selector,fmt='integer'):
 value=load(path)
 for k in selector:value=value[k]
 display=str(value) if fmt=='integer' else f'{100*value:.6f}' if fmt=='percent6' else f'{value:.12g}'
 ledger.append(dict(label=label,source=path,source_sha256=sha(path),selector=selector,format=fmt,value=value,display=display));return display
A='results/E194/v1/summary.json';B='results/E199/v1/summary.json';C='results/E192/v2/summary.json';D='results/E193/v1/summary.json';table4=[];table5=[];table6=[]
section='''## 7. Recovered historical source, with unresolved replication units

The cited SeedLing source archive is now recovered at pre-release commit15b39d62fe954a4f41f3d90ee2af4ca76ead5e0d[7]. E192 qualifies the actual5,457,920bytes and Gitblob2696bc9792fae0d0db2d2d039c89a6f790c74ef4with independent headers/payload hashes; an initial root-directory rejection and its registered root-only correction remain preserved. This improves provenance over replacing the dataset with a later collection. It does not identify the original380selected files or reproduce their exclusions, normalization or splits.

| Preserved source quantity | Observed |
|---|---:|
'''
for label,path,selector in [('Archive bytes',C,['archive_bytes']),('Archive headers',C,['members']),('Regular files',C,['regular_files']),('Literal base IDs',C,['literal_base_ids']),('Nonempty allocated body references',D,['nonempty_both_reference_view_rows'])]:
 row=[label,evidence('Inventory '+label,path,selector)];table6.append(row);section+='| '+' | '.join(row)+' |\n'
section+='''
Source inventory. Observed file/ID counts are not certified counts of independent languages. Eight files with only1–3LFsource lines yield empty body allocations, plausibly but not demonstrably the original eight formatting exclusions. Published352languages, original380benchmark selections,388files and360literalbaseIDs are different units. Every source variant/short file remains preserved.

E193 freezes each exact payload into first-four-line reference prefix,66%body reference,17%CAL and remainingFINALranges. The firstfourlines include translated content rather than reliable metadata, so E194 explicitly pools the already-exposed prefix with referenceTRAIN. Only its separately registered CALrole supplies queries. FINAL and native holdouts remain closed. Two fixed Unicode views and three unchanged original score equations were registered before CALdecoding; all388nominal queries remain, including eight unscorable cases. Originalpattern/frequency functions are preserved and independently cross-checked[8].

| View | Metric | Correct base IDs /388 | Accuracy % | Eligible for absence gate | Max known distance | Min absent distance |
|---|---|---:|---:|---:|---:|---:|
'''
for view in ('LITERAL_WS','LETTER_RUN_NFC_LOWER'):
 for method in ('ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY'):
  key=view+'__'+method;selector=['configurations',key];row=[view,method,evidence(key+' correct',A,selector+['unique_correct_base_ID_queries']),evidence(key+' accuracy',A,selector+['nominal_accuracy'],'percent6'),evidence(key+' eligible',A,selector+['eligible_queries']),evidence(key+' known',A,selector+['max_known_minimum'],'decimal12g'),evidence(key+' absent',A,selector+['min_absent_minimum'],'decimal12g')];table4.append(row);section+='| '+' | '.join(row)+' |\n'
section+='''
Table4. All six configurations are shown without winner selection. The primary letter-run pattern score329/388exceeds length271/388; paired comparisons contain74pattern-correct/length-wrong cases and16reverse cases. This positive conditional pattern signal narrows the interpretation of the earlier four-Bible highagreement: length is important, but those small controls did not prove that repetition contributes nothing in every corpus.

All six acceptance gates fail. They require at least 300 eligible queries, all eligible known-source predictions uniquely correct, and strict separation between largest known match distance and smallest match when the entire correct base-ID group is removed. No threshold is chosen. The failure concerns this rule, not a theorem that every possible rejection method must fail. Related translations/orthographic variants, documentary IDs, source selection and representation still limit generalization.

## 8. Terminal-allograph transport changes the detector's invariants

Ordinary one-to-one relabeling and within-word permutation preserve multiplicity partitions. A position-conditioned symbol split need not: replacing a repeated ending symbol with a new form splits its count. E199tests this elementary condition, not a new mathematical theorem or an actual historical alphabet[9]. Only the already-exposed E193prefix/referenceTRAIN text is used; its firstfloor75%tokens supply references and the rest engineeringqueries. CAL/FINALremain unused. These are reused adaptive data, and their queryroles differ from Table4.

The fixed operators map codepoints to positive opaque IDs and optionally make the final ID negative. TOP5chooses the five most frequent reference-prefix types, tiesascendingID; ALLmarks every ending. Both are exactly reversible by absolute value. Negative symbols are terminal and at mostone occurs per word in every source language by construction. Existing final codepoints/attachedmarks are retained; codepoint counts do not certify physicalletters. QUERY_ONLY leaves candidate references ordinary; BOTH transforms both sides under the same rule. No inventory/threshold/key is chosen from query success.

| Fixed scenario | Pattern correct /388 | Frequency correct /388 | Length correct /388 |
|---|---:|---:|---:|
'''
for scenario in ('MONO','TOP5_QUERY_ONLY','ALL_QUERY_ONLY','TOP5_BOTH','ALL_BOTH'):
 row=[scenario]+[evidence(scenario+' '+m+' count',B,['scenarios',scenario+'__'+m,'correct_base_ID_queries']) for m in ('ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY')];table5.append(row);section+='| '+' | '.join(row)+' |\n'
section+='''
Table5. All 15 outcomes retain388queries,387scorable. All three registered pattern predictions pass: both query-only operators impair recognition, and ALLboth restores part of the ALLquery-onlyloss. Restoration remains partial; it does not recover an unknown real mapping. All five length matrices/decisions are bit-exact, with241correct cases. Patterns and sortedfrequencies change through representational splitting rather than altered wordlength.

A selected terminal split changes an individual pattern iff that type also appeared earlier in the word. Each changed retained word increases distinct-type count by one; every length and>50exclusion stays fixed. Separately coded Unicode segmentation/encoding/integercounts and2,258,160 scalar affinity scores verify all results within fixed tolerances, after 2,904 small generated cases and 45 scientific fixtures. This identifies a detector assumption and gives a constructive example of terminal-only symbols in arbitrary languages. It neither shows the manuscript uses this operator nor confirms/refutes Hebrew generally; known/absent acceptance remains unvalidated.

![Saved aggregate known-source and terminal-form results](figures/recovered_source_and_allography.png)

Figure2. Every fixed metric in both recovered-source views and allfive encoding scenarios. Bars show nominal known-source accuracy with denominator388, not confidence/posterior probability. Panels use different text roles and are not pooled or interpreted as a same-split improvement. No source text or model was rerun to make the plot.

<!-- pagebreak -->

'''
a=text.index('## 7. Limits, implications and next research gate');text=text[:a]+section+text[a:];text=text.replace('## 7. Limits, implications and next research gate','## 9. Limits, implications and next research gate');text=text.replace('Original Hauer-Kondrak benchmark inputs and complete upstream normalization are missing.','The cited historical source archive is recovered; the exact Hauer-Kondrak selected cohort, exclusions, upstream normalization, splits and native Currier input remain unresolved.');a=text.index('Further normalization or threshold search is paused.');b=text.index('## Reproducibility and status',a);text=text[:a]+'''Further normalization or threshold search remains closed on these exposed controls. Later known-key and constrained-decoding studies already test lexical coverage and ambiguity; successful dictionary matches still do not certify a mapping. The new evidence strengthens a different next gate: independently justify representation, physicalglyphs and historical encoding assumptions before interpreting native language proximity. Competing executable mechanisms should retain correct-source, wrong-source and absent-source controls and make frozen unseen predictions without word-by-word repairs. No new native score or outcome-selected inverse mapping is proposed here.

'''+text[b:];text=text.replace('The companion E062 evidence ledger links each table/figure value to an immutable result selector.','The original E062 ledger remains preserved; E200 adds exact saved selectors/source hashes for the new tables and figure.');text+='''

[7] Emerson,G.,Tan,L.,Fertmann,S.,Palmer,A.,Regneri,M.(2014). SeedLing: Building and Using a Seed Corpus for the Human Language Project. ComputEL,77–85. https://aclanthology.org/W14-2211/ DOI10.3115/v1/W14-2211. Historical repository: https://github.com/alvations/SeedLing/tree/15b39d62fe954a4f41f3d90ee2af4ca76ead5e0d . Preserved documentary reviewLR006 and byte/headerqualificationE192.

[8] VoynichAI E193–E194: role-preserved recovered-source qualification, alloriginal known-source scores and failed known/absent acceptance gates, October2026. These are reconstructed source controls, not exact 2016 replication.

[9] VoynichAI E199: reference-only terminal-allograph transport, fixedoperators/allscenario outcomes/integerlemmas/scalarverification, October2026. Earlier E055/E075 orthographic/final-set controls remain separate.
'''
(P/'manuscript.md').write_text(text,encoding='utf8')
for ext in ('png','svg'):shutil.copyfile(Path('papers/language_fingerprints/v0.2/figures')/('ranking_and_rejection.'+ext),P/'figures'/('ranking_and_rejection.'+ext))
readiness='''# Internal methods note v0.3 readiness

Local unsubmitted/unreviewed draft,4October2026. No assigned author/venue or decipherment/language/cipher-family claim. Earlier v0.1/v0.2 and E062 artifacts remain unchanged; v0.3 adds recovered-source and terminal-representation evidence, not merely typography.

Before external circulation/submission: independent historical/statistical/paleographic review; novelty/prior-art comparison beyond elementary invariance; human authorship/responsibility; per-source translation rights and archive redistribution audit; original software attribution CC BY-SA4.0; reproducible release packaging without ignored/licensed/raw environments; exact downstream2016cohort/preprocessing/split resolution or explicit remaining limitation. No publication/contact authorized.

All new text roles/exposure limitations stay explicit. E194's frozen CAL is distinct from E199's reused reference-only75/25division; source variants/relatedtranslations are dependent. All six new rejection gates failed, all previous failures retained; no unknown-language posterior or threshold/normalization rescue. Positional terminal symbols are constructed language-neutral controls, not proof about real Voynich glyphs. Native FINAL remains closed; document grouping/physicalglyphlabels and field expertise unresolved.

Next: independently justified physical/historical representation and falsifiable competing mechanisms, not a convenient native bestmatch. The separate E198 reader experiment remains active and is not part of this manuscript's measured claims.
''';(P/'READINESS.md').write_text(readiness,encoding='utf8');dump(O/'tables.json',dict(table4=table4,table5=table5,table6=table6));dump(O/'numeric_evidence.json',dict(entries=ledger,original_ledger_path='results/E062/v1/numeric_evidence.json',original_ledger_sha256=sha('results/E062/v1/numeric_evidence.json'),original_manuscript_sha256=sha(oldpath)));figure={}
for panel,path,groups,title,labels in [('E194',A,['LITERAL_WS','LETTER_RUN_NFC_LOWER'],'Frozen recovered-source CAL',['Literal whitespace','Letter runs']),('E199',B,['MONO','TOP5_QUERY_ONLY','ALL_QUERY_ONLY','TOP5_BOTH','ALL_BOTH'],'Reference-only terminal-form operators',['Ordinary','Five/query','All/query','Five/both','All/both'])]:
 values={}
 for group in groups:
  for method in ('ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY'):
   key=group+'__'+method;selector=['configurations',key,'nominal_accuracy'] if panel=='E194' else ['scenarios',key,'nominal_accuracy'];value=load(path)
   for k in selector:value=value[k]
   values[key]=100*value;ledger.append(dict(label='Figure2 '+key,source=path,source_sha256=sha(path),selector=selector,format='percentage_float',value=value,display=100*value))
 figure[panel]=dict(groups=groups,title=title,labels=labels,values=values,denominator=388)
dump(O/'figure_data.json',figure);dump(O/'numeric_evidence.json',dict(entries=ledger,original_ledger_path='results/E062/v1/numeric_evidence.json',original_ledger_sha256=sha('results/E062/v1/numeric_evidence.json'),original_manuscript_sha256=sha(oldpath)));dump(O/'draft_build.json',dict(status='built_pending_numeric_visual_review',writer_sha256=sha(__file__),new_numeric_entries=len(ledger),table_rows=dict(table4=6,table5=5,table6=5),old_manuscript_unchanged=sha(oldpath)==r['inputs'][oldpath.as_posix()],new_corpus_measurements=False));print(dict(status='draft_built',entries=len(ledger)))
