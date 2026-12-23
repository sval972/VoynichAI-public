from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E476_preregistration.json');f=load('data/metadata/E476_completed_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E476_CONTINUATION');check_guard('E476_CONTINUATION_AUDIT')
s=load('results/E476/v1/summary.json');a=load('results/E476/v1/independent_prediction_audit.json')
assert a['status']=='pass'
table='| Text | View | Queries | Unseen-unit abstentions | Complete unique correct | Uncertified unanimous | Wrong unanimous |\n|---|---|---:|---:|---:|---:|---:|\n'
for r in s['systems']:
    c=r['classifications']
    table+='| '+' | '.join(map(str,[r['name'],r['mode'],r['queries'],
           c.get('UNSEEN_UNIT_ABSTAIN',0),r['complete_unique_correct'],
           c.get('PARTIAL_LIST_UNANIMITY_UNCERTIFIED',0),r['partial_unanimity_wrong']]))+' |\n'
report='reports/E476_INFERRED_KEY_CONTINUATION_REPORT.md'
Path(report).write_text('''# E476 — Truncated key lists can agree unanimously on wrong new words

Among 9,807 known TRAIN continuation word/view queries, 520 had a single reading shared by every key in a censored candidate list. Fifty-three of those unanimous readings were wrong (53/520, about10.2%). They remain explicitly uncertified partial-list agreement. This demonstrates that agreement among the keys returned so far cannot substitute for coverage of the true key or a complete search.

All 1,351 complete model-unique readings were correct. A further101queries had proved ambiguity, 162were covered but had no returned keys from their censored search, and 7,673contained at least one unit unseen in the supplied clues and therefore abstained. These categories exhaust all9,807queries. Two cyclic wrong-target comparisons matched complete unique predictions because consecutive query words were literally identical; such coincidences were retained.

'''+table+'''

The 1,351 complete unique predictions are a controlled consequence of retaining the valid true key in complete correct-crib searches; they are not a measured Voynich decoder accuracy. Multiple keys can agree on one word without a unique key. Conversely, disagreement between two valid candidate predictions proves model ambiguity even if the list is incomplete.

All four documents and all three unit views were retained. Queries are every eligible source-order word after the last crib, with duplicates preserved. These words were already exposed reference TRAIN material in E468; this is continuation generalization under a known encoding, not pristine validation, independent translations or period handwriting. Unit views can select different words, so pooled ratios do not isolate segmentation or rank languages.

Ten classification fixtures passed. An independent audit reconstructed every source index, candidate-reading set, abstention, truth comparison and wrong-target control, including80,214direct key/word reconstructions. It used immutable E475 candidates; no inference rerun or new key choice was made. The true words were used only to assess predictions, not to select a preferred key or correct its values.

Outputs were bound before audit. Producer body0.89seconds; guarded execution/audit3.01/3.07seconds, no physical storage events. No native/protected text, images, language claims, model training, GPU, Azure, network or publication.

Next retain this caution in the research strategy and internal methods paper: a decoding proposal must report search completeness, unseen-unit coverage, alternative readings and genuinely new predictions. A manuscript crib also needs independent picture/inscription and reading evidence; numerical agreement alone cannot establish its meaning.

## Plain-language explanation

**Question.** Do possible keys learned from a few known words work on additional words?

**Approach.** We kept every candidate key and asked it to read later words, refusing words with unfamiliar units. We separated complete searches from searches that had stopped early.

**Findings.** Complete-search agreement was correct in the known controls. But53words had unanimous yet wrong readings from incomplete candidate lists. Most words could not be read because the clues had not covered their units.

**Limitations.** These are known-text controls, not manuscript translations. Agreement can be misleading when the right answer has not entered the candidate list.

**Next step.** Require new-word predictions, coverage and alternative readings when assessing any proposed manuscript key.

[Protocol](../experiments/E476_INFERRED_KEY_CONTINUATION_PROTOCOL.md), [summary](../results/E476/v1/summary.json), [independent audit](../results/E476/v1/independent_prediction_audit.json).
''',encoding='utf8')
dump(Path('results/E476/retention_validation.json'),dict(status='pass_known_prediction_controls',
 queries=9807,complete_unique_correct=1351,partial_unanimity=520,
 partial_unanimity_wrong=53,unseen_unit_abstentions=7673,
 native_decipherment_or_language_truth=False))
print(dict(sealed=seal('E476',report,
 'E476 known continuation: 1,351 complete-search unique readings correct, but 53/520 truncated-list unanimous predictions wrong; 7,673 unseen-unit abstentions. All 9,807 queries and 80,214 key/word predictions audited.',
 ['src/statistics/unit_expansion_prediction.py','tests/test_unit_expansion_prediction.py'],
 'Known TRAIN continuation predictions, coverage and false partial consensus; no native translation',bindings)))
