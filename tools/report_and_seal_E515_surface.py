from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E515_preregistration.json');f=load('data/metadata/E515_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E515/v1/summary.json');a=load('results/E515/v1/independent_source_layer_audit.json');assert a['status']=='pass';check_guard('E515_FIXED_TRAIN_SURFACE_APPLICATION');check_guard('E515_SOURCE_SURFACE_AUDIT');report='reports/E515_FIXED_TRAIN_SURFACE_LAYER_REPORT.md'
Path(report).write_text('''# E515 — Preserved source layers expose incomplete analyses and one empty source

P1/P2/P3/P4 supportedunderdeclaredscope. The eightfrozenTRAINsources total661511bytes, allrawUTF8/line/field content roundtrips exactly. Sevencontainstructurallyaccepted text; the85byteArthaśāstrafile isdocumentary-onlyNO_USABLE_TEXTandretained. No replacement, normalization, lookupfield orprotectedvaluesused. Twenty-fivefixtures rerun; independentinterval-coverage/source-layer audit checks all534acceptedblocks/2743outerFORMtokens/4283analysisintegerrows andretainsone refusedblock. Refusalreason/integrity checked, notentireindependentreimplementationofnegativeparser predicates. Storageclean.

Amongacceptedblocks,522commenttext/FORMreconstructions exactlyagree and12differ. Differencescanincludewordsmissingfromanalysisrows, notmerelyspacing. Rawcomments/records/bothderivedlayers retained. One Abhidhānacintāmaṇiblock refuses becauseanintegerchildFORMis `_`, althoughitsMWTouterFORMisvisible; this isour explicitconservativesubset refusal, not a declarationthattheunderlyingsourceiscorrupt. Choosinganotherlayerorweakeningtheparserwouldrequireanexplicitseparatepolicy, notsilentrepair.

ContiguousanalysisIDs andtenfields donotguaranteecompletewrittencontent. A reconstructedrow stream canomit material shownby#text, creatingfalse neighbors iftreatedascompletecontext. Neither exactlayeragreement norcomments certifyoriginalorthography, anindependent witness orgrammartruth. Defaultspaces andproviderwordgroupingaredeclaredrepresentations. Sourcefolders/root-commentaryrelationships andTRAINroles unchanged; countsdescribeonlythese fixedprobes, not271textcorpus orindependentlanguageexamples.

Nextfreeze anexploratorySTRICT_LAYER_AGREEMENTpilot: keepall522agreeingblocks, retain/rejectthe12differences/one refusal asseparatecontexts withoutstitchingthroughorrewritingthem; noempty-source replacement. Contextprior mustbe separatelyqualifiedandfrozen beforeknownkey scoring. Source-gap handling foroldknownreference[missing?]andTRAIN-only56line scope remains explicit. No prior trained, language identified, key scored ornative/protecteddataopened. Allrawfiles andliteralcolumns retained.

## Plain-language explanation

**Question.** Can the annotation's word rows safely provide continuous text for context learning?

**Approach.** We applied the qualified parser to the same fixed training files and independently compared the reconstructed strings with the source comments.

**Findings.** Most agree, but twelve differ materially; some analyses omit words. One block has an unknown form and one source has no text.

**Limitations.** A correctly parsed file is not necessarily complete original text. The different layers are from the same provider and do not independently confirm one another.

**Next step.** Freeze a conservative pilot representation using exact agreements, preserve the other cases and reset context across gaps before testing a scoring model.
''',encoding='utf8')
dump(Path('results/E515/retention_validation.json'),dict(status='pass_preserved_fixed_TRAIN_layers',files=8,usable_files=7,accepted_blocks=534,refused_blocks=1,surface_tokens=2743,analysis_integer_rows=4283,exact_layer_agreements=522,layer_differences=12,source_bytes=661511,context_prior_not_adopted=True))
print(dict(sealed=seal('E515',report,'E515eightTRAINsources rawroundtrip661511bytes;534acceptedblocks/2743FORMtokens,522layeragreements/12differences,oneunknown-formrefusal/oneemptyfile retained. Independentprojectionauditpass.',[],'Preserved provider surface/analysis layers on fixed TRAIN sources, not original-text or context-prior certification',bindings)))
