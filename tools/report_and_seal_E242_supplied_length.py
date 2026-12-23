from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E242/v1');s=load(O/'summary.json');v=load(O/'validation.json');groups=load(O/'strata.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E242_supplied_length.py') and (v['fixtures'],v['graph_replays'],v['independent_literal_length_forward_cases'])==(73,128,64);guards=[check_guard(t) for t in ('E242_supplied_length_v1','E242_independent_supplied_length_v1')];assert all(g['direct_base_runtime'] for g in guards)
table='\n'.join(f'| {r["language"]} | {r["kind"]} | {"matching" if r["arm"]=="MATCHING_TRIGRAM" else "other"} | {r["old_edit_errors"]} → {r["edit_errors"]} | {r["old_exact_messages"]} → {r["exact_messages"]} | {r["improved_messages"]} / {r["regressed_messages"]} |' for r in groups if r['rate']=='0.03')
p=Path('reports/E242_SUPPLIED_LENGTH_KNOWN_KEY_REPORT.md');assert not p.exists();p.write_text(f'''# E242 — Supplying the true length removes the remaining natural practice-text error

2026-10-04. All seven registered supplied-length recovery gates pass, with a complete independent numeric audit. The solver receives both the known key and true120-character length. This is extra-information practice evidence, not a Voynich length estimate, hidden-key solution or language identification.

## Question and fixed setup

E235's normalized known-key parser recovers Latin natural-loss text exactly but makes two English edits in a wrong-length reading. We now restrict each unchanged practice message to its known120-character length. All64old case/model arms are parsed under normalized and original odds weights, giving128outputs. No emissions, source/book/context/rate/token/selection change is introduced.

Both scales have identical within-length paths, tied optima, lexical choices and conditional masses; all numeric weights differ by23^120 exactly. This is the E241 cancellation identity. It does not choose the length without outside information. The source target remains the declared23-letter stream, with original word spaces and other excluded spelling features absent.

## Reading results

All eight matching natural-loss messages are exact: **Latin0/480edits and English0/480**, pooled **2 → 0** versus E235. One English message improves, none regresses. All64zero-loss outputs are exact and all128literal truths remain supported. Every selected reading has the supplied120letters.

Other-profile natural readings are also exact. Thus this positive gate does not establish language identity or rescue E235's earlier error-discrimination gate. The present protocol asks a separately frozen reading question with additional supplied information.

Each row has four repeatedly used messages, not four independent sourceworks. Only normalized arms are tabulated; the other weight scale repeats their readings exactly.

| Source profile | Text kind | Scoring profile | Edits /480characters, old → supplied length | Exact messages, old → new | Improved / regressed |
|---|---|---|---:|---:|---:|
{table}

Latin shuffled readings **regress2→4edits** under both profiles, in one message each; exact counts remain3/4. English shuffled matching improves8→4edits in two messages, but the other profile remains2edits; exact counts do not change. A true length is therefore not sufficient for exact reading of every artificial message. These are invertible known-answer scrambled controls, not a semantic acceptance/rejection test.

## Audit, limits and next decision

All **73fixtures**, **128qualified graph replays**, **64independent literal length-forward case/arms**, **64exact scale pairs** and **1106normalized character rows** check exactly. The numeric oracle reconstructs substring components/barriers and tracks emitted length without using the production graph for expected counts/masses/best weights/counts or true/selected string masses. Large lexical fields are shared qualified replay; full independent large lexical extrema remain unqualified.

Guarded primary {guards[0]['seconds']:.2f}s and audit {guards[1]['seconds']:.2f}s, no physical storage errors and all prior hashes exact. Direct-base OP001guard controls the actual interpreter. No native/CAL/FINAL/newsource/public-example confirmation, GPU, Azure, reset, publication or researcher contact entered the experiment.

The result isolates the earlier natural reading floor: length uncertainty can select a wrong text even after character normalization and with the correct key. It does not tell us how to infer native message length or restore ordinary word boundaries. E233's original search failures and E238's negative emission result remain preserved.

Finish E236/E240's unchanged hidden-key/search audits. Then prepare separately registered broader practice groups from sealed existing sources, excluding the previous quartetgroups. Both unknown-key recovery and actual rejection controls must generalize before native use. Any inferred stopping/length model needs its own source-faithful contract; supplying the correct length cannot stand in for that model.

## Plain-language explanation

**Question.** Was the last practice-text error caused by guessing the number of letters incorrectly?

**Approach.** We gave the decoder the correct key and told it the true passage length. Everything else stayed fixed, and an independent audit checked the calculations.

**Findings.** All eight natural passages became exact. Scrambled passages still had errors, including a Latin regression.

**Limitations.** We supplied information that we do not know for Voynich. Both language models read the natural passages correctly, so this does not identify a language or decipher the manuscript.

**Next step.** Finish the hidden-key audits and test different sourcegroups before considering a manuscript reading.

[Protocol](../experiments/E242_supplied_length_protocol_v1.md), [all groups](../results/E242/v1/strata.json), [audit](../results/E242/v1/validation.json).
''',encoding='utf-8');dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,explicit_extra_key_length_information=True,shuffled_Latin_regression_preserved=True,no_language_or_native_claim=True,gates=s['gates']));paths=['tests/test_E242_supplied_length_helpers.py','logs/project_state_archives/PROJECT_STATE_pre_E242_audit.md','logs/project_state_archives/ROADMAP_pre_E242_audit.md'];n=seal('E242',p.as_posix(),'E242 suppliedkey+truelength practicePASS:all8natural matching messages exact, pooled2→0edits. Otherprofiles alsoexact; shuffledLatin2→4regression/Englishmatching8→4retained.73fixtures/128replays/64independent length-forward cases/64scale pairs/1106rows exact. Extra supplied information, not inferred length/language/native decryption.',paths,'explicit supplied-key/supplied-length practice diagnostic; natural error floor removed, shuffled regression and language limits retained');print(dict(status='sealed',paths=n))
