from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E510_preregistration.json');f=load('data/metadata/E510_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E510/v1/summary.json');a=load('results/E510/v1/independent_BFS_role_audit.json');assert a['status']=='pass';check_guard('E510_CONTEXT_DOCUMENT_ROLES');check_guard('E510_CONTEXT_ROLE_BFS_AUDIT');report='reports/E510_CONTEXT_WHOLE_TEXT_ROLE_REPORT.md'
Path(report).write_text('''# E510 — External context texts assigned whole-source roles before inspection

All271pinned text-directory entries retain separate source/version/tree identities. Fixed conservative title-prefix coupling gives20pairrelations/251groups; SHA256bucket policy allocates197PRIOR_TRAIN/35PRIOR_VAL/39PRIOR_FINALtext folders. Eight firstTRAINfolders in exact sortedpath order selected for a later schema probe; no handwriting, word, genre or scoring outcome informed selection. No corpusbody values inspected, all exposureflags false. Existing Voynich/known-control splits unchanged.

Prefix coupling is a role-conservatism hypothesis, not proof of textual kinship or independence. It may overgroup unrelated titles and miss genuinely related works. Raw titles/case/Unicode/versions unchanged; every witness separate, no corpus merge. Roles apply to entire source folders so chapter/line relatives cannot cross roles within one listed text. Unknown other families/writers/dates/genres retained. These counts are metadata, not corpus word statistics or exactrandomsampleproportions.

Eight fixtures pass. Independent BFS-prefixgraph/directhash reconstruction agrees with every group, role, sourceidentity and firsteightTRAIN selection without importing the allocator. Outputs frozen before audit, physicalstorage clean. No networkrequest, corpus/modeldownload, native/protectedtext/image values, prior fitting, Unicodeconversion, GPU/Azure or externalcontact.

Next separately acquire pinned metadata and firstchapter bodies only from those eightTRAINfolders, under blobhash/size/role gates. Do not read global lookup files: their entries mayderivefrom protectedtexts. Investigate surfaceFORM/multiwordtoken versuslemma/unsandhied representations and the recorded documentation inconsistency before proposing a context prior. Protected externalVAL/FINALvalues remainclosed until a frozen evaluation. Known-language control only; no Voynich language assumption.

## Plain-language explanation

**Question.** How do we keep new context data from leaking evaluation answers?

**Approach.** We assigned complete text folders to training or protected roles using a fixed rule before reading their contents. Obvious title-prefix relations share a role.

**Findings.** There are197training,35validation and39finaltextfolders. Eight training folders are fixed for an initial structure check.

**Limitations.** Folder separation does not prove the texts have independent authors or are unrelated. We have not read them or trained a model.

**Next step.** Inspect only the fixed training sample, preserve raw sources and qualify the word representation before testing context scoring.
''',encoding='utf8')
dump(Path('results/E510/retention_validation.json'),dict(status='pass_metadata_only_whole_text_roles',directories=271,groups=251,prefix_pairs=20,roles=s['roles'],selected_train_folders=8,all_body_values_unexposed=True,not_independent_text_family_claim=True))
print(dict(sealed=seal('E510',report,'E510 wholetext metadata roles197TRAIN/35VAL/39FINAL,271folders/251prefixcoupledgroups;8fixedTRAINschemafolders, independentBFS/hash auditpass. No corpusvalues.', ['src/corpus/context_source_roles.py','tests/test_context_source_roles.py'],'Metadata-only role allocation before external context corpus inspection',bindings)))
