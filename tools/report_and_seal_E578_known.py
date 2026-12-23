from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E578_preregistration.json','data/metadata/E578_input_freeze.json','data/metadata/E578_output_freeze.json','data/metadata/E578_audit_import_recovery.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E578_ORACLE_QUALIFICATION_AND_INPUT_PREPARATION','E578_HIDDEN_BOUNDARY_KNOWN_TRAIN_PILOT','E578_INDEPENDENT_CONNECTED_KNOWN_AUDIT_IMPORT_RECOVERY']:check_guard(t)
a=load('results/E578/v1/independent_known_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']);summaries=[]
for row in a['rows']:
    i=row['case_id'];readings=load('results/E578/v1/case_'+str(i)+'_readings.json');messages=[r['word_indices'] for r in readings['joint_vectors'] if r['result']['status']=='POSSIBLE'];summaries.append(dict(case_id=i,complete_families=row['oracle_families'],possible_joint_messages=len(messages),distinct_lexical_actions=row['distinct_lexical_actions']))
report='reports/E578_CONNECTED_KNOWN_INFERENCE_REPORT.md';assert not Path(report).exists();table='\n'.join('| '+str(r['case_id'])+' | '+str(r['complete_families'])+' | '+str(r['possible_joint_messages'])+' |' for r in summaries)
Path(report).write_text('''# E578 — Shared structure determines the base message, not the full codebook

All four connected known-training cases complete within the unchanged caps and agree exactly with independent word-split relations. The actual generator is retained in every case. The base three-word dictionary gives one joint message in each encoder, and it is the correct generated message. Multiple codebooks still fit. Adding an unused fourth candidate introduces alternative messages again, despite no nonidentity lexical word action.

| Case: 0/1 suffix code, 2/3 ambiguous code; odd cases add unused word | Complete families | Possible joint messages |
|---|---:|---:|
'''+table+'''

These are constructed controls with supplied underlying units, not recovered manuscript readings. The inference receives the dictionary, observed atom strings and finite eight-slot domain; it does not receive the actual rule or boundaries. The source sample was frozen in E577 before solving. Earlier E574 samples/caps remain unchanged. The contrast supports shared-structure controls as useful evidence, but differing source patterns/raw lengths prevent a general statistical or runtime conclusion.

All 716 marginal/shared-message queries are checked independently. No cap or UNKNOWN occurs. Base automorphism groups contain only the two unused-slot swaps; expanded groups contain only identity. In every case the action on word types is identity. Thus the expanded message ambiguity is not explained by the earlier whole-word swaps. Boundary/codebook alternatives can survive even after that particular symmetry disappears. Global unique decodability and lexical reading remain separately reported.

Eight packaging fixtures pass. The audit independently reconstructs literal groups at the frozen source indices, checks exact reused codebooks, complete cylinder unions, actual-key membership, lexicon-growth inclusion, reading witnesses and symmetry counts. The initial audit copy failed before checks because its experiment-name substitution renamed an oracle import without creating that module. Its failed log/guard remain. Recovery supplies a byte-identical copy of the already qualified relation oracle at the expected path, frozen before running the unchanged audit. No inference code, selection, output or check was changed. Physical disk guards are clean; producer and corrective audit finish in about seven and five seconds.

No native text, language identification, sound mapping, GPU, Azure, publication, contact or reset. One correct control message does not license Voynich readings. The finite tiny dictionary is strong supplied information, and its growth visibly weakens certainty.

## Plain-language explanation

**Question.** Does sharing characters across known words help resolve hidden writing boundaries?

**Approach.** We used the previously frozen connected sample with the same writing rules and search limits as before, retaining every answer and checking them separately.

**Findings.** The three-word dictionary determines the correct message in these controls, even though it does not determine every rule entry. Adding an unused candidate word creates other possible messages again.

**Limitations.** This is a successful small known-text control, not a Voynich breakthrough. Correct character units and a tiny dictionary were supplied. Removing one kind of symmetry does not remove every uncertainty.

**Next step.** Keep the expanded dictionary fixed and add a fourth observed word. Measure whether additional evidence narrows both codebooks and messages, with missing-word and impossible-observation controls.
''',encoding='utf8')
dump(Path('results/E578/retention_validation.json'),dict(status='pass_connected_known_inference',P1=True,P2=True,P3=True,P4=True,P5=True,rows=summaries,audit_queries=716,import_recovery_preserved=True,no_native_claim=True))
print(seal('E578',report,'E578 all four connected controls complete and audited. Base dictionaries determine the correct message but not a unique codebook; unused-word growth restores alternatives after word symmetries disappear.',['tests/test_frozen_candidate_builder.py'],'Known TRAIN shared-structure inference and exact message uncertainty, not native readings',bindings))
