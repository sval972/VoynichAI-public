from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E415_preregistration.json');audit=load('data/metadata/E415_audit_freeze_v1.json');verify_bindings(reg['bindings']);verify_bindings(audit['bindings']);a=load('results/E415/v1/independent_validation.json');assert a['status']=='pass'
for tag in ['E415_SOURCE_ROUTE_PRODUCER','E415_SOURCE_ROUTE_INDEPENDENT']:check_guard(tag)
report='reports/E415_SOURCE_ROUTE_LEXICAL_QUALIFICATION_REPORT.md';text=f'''# E415 — Keys, unit routes and literal outputs must remain separate

A1–A5 PASS. All5,733 finite overlapping-codebook cases match an independent forward dictionary-rendering oracle on their entire key/route/output sets: {a['full_answers']} full answers across {a['fixed_route_subruns']} fixed-route subruns. Nine fixtures pass. All fifteen cap controls preserve valid subsets and appropriate certification refusal; {a['censored_cap_controls']} are censored. Full source-free parse graphs, source lines, every subrun/private-use bijection, local candidate domain and answer signature retained and independently checked.

The oracle enumerates injective codeword-to-A/B assignments, renders each plaintext dictionary word forward, then joins full input strings while requiring all assigned units used. It does not call the inverse graph walker, atomic adapter or E376 solver. The producer enumerates inverse routes then solves each fixed atomic route tuple. Agreement provides exact finite arithmetic qualification under this declared model. No native or comparative vocabulary fits yet.

The prospective 000 control uses codeword0(U0) and00(U1). Key U0->A/U1->B produces both AB via(U0,U1) andBA via(U1,U0). Both share the same key and encoded spelling while disagreeing on grouping and reading. Thus non-prefix-free codebooks require complete key/route/output alternatives; deduplicating by key alone would silently discard valid readings. They need not be the only keys or readings in that controlled case. These are invented labels, not manuscript letters.

Exact conservative combination/solution/node caps propagate from fixed-route runs; graph/path caps also refuse certification. Time is cooperative between subruns, not a certified hard deadline within a fixed-route solve. A complete search is complete only within the explicit codebook/dictionary/substitution family. This qualification covers valid literal input inventories; the wrapper does not eagerly validate malformed dictionary objects when no route exists, so later callers must explicitly validate their frozen inventories. No invalid-input universality claimed. Source-defined routes still do not prove actual handwriting segmentation or historical truth.

Producer5.48seconds/1.26MB, independent phase under its300second budget, physical guards about9.08seconds/10.92seconds and clean. No native text/image, comparative fit, protected value, source decoder, download, GPU or Azure. Old E414 canonical zeros/E412 arbitrary-block ambiguities remain unchanged. Next separately freeze the same six exposed TRAIN strings/two exact source tables/four fixed vocabularies, retaining every alternative source route and raw subrun.

## Plain-language explanation

**Question.** If a transcription spelling can be divided several ways, can one letter key still produce more than one reading?

**Approach.** We built many small examples whose answers can be checked from the plaintext forward. We compared those answers with a solver that works backward from the encoded spelling.

**Findings.** Yes. The same key can give different readings if the groups can overlap. Our solver now keeps the grouping together with the key and words, and all small controlled cases agree with the independent check.

**Limitations.** This verifies the calculations, not the Voynich units or language. Incomplete searches cannot prove uniqueness or absence, and dictionary matches do not establish meaning.

**Next step.** Apply this qualified family to the six fixed manuscript strings using only groupings explicitly present in the preserved transcription tables.
''';Path(report).write_text(text,encoding='utf8');dump(Path('results/E415/retention_validation.json'),dict(status='pass',finite_cases=5733,full_answers=a['full_answers'],fixed_route_subruns=a['fixed_route_subruns'],caps=15,predictions=a['predictions'],allgraphs_subruns_key_route_outputs_preserved=True,no_native_or_comparative_fits=True));bindings=dict(reg['bindings']);bindings.update(audit['bindings']);bindings['data/metadata/E415_audit_freeze_v1.json']=sha('data/metadata/E415_audit_freeze_v1.json');note=f"E415 route arithmetic:A1–A5PASS/5733fullsets/{a['full_answers']}answers/{a['fixed_route_subruns']}subruns/9fixtures/15caps. Samekey can produce different routes/readings; allretained/independent forward oracle exact/clean guards. Validliteral-input scope, no nativefits; next frozen fullsix source-route application.";print(dict(status='sealed',paths=seal('E415',report,note,['tests/test_E415_source_route_lexical.py'],'Non-prefix-free codebook routes and injective lexical assignments with complete answer identity',bindings)))
