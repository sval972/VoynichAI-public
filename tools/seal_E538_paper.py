from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E538_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E538_build_binding_v1.json')['bindings']};verify_bindings(bindings);a=load('results/E538/v1/independent_paper_audit.json');assert a['status']=='pass'
for tag in ['E538_INTERNAL_PAPER_V010_BUILD','E538_INTERNAL_PAPER_V010_AUDIT']:check_guard(tag)
paper=Path('papers/component_cipher_controls/v0.10')
(paper/'audit_status.md').write_text('PASS internal exact38newclaims/38displays,1001inheriteddefinitions unchanged, figure data/visual review and local links. Scoped selected inputs, not fresh global archive audit or external replication. Original pending draft/readiness preserved; unsubmitted/unpublished, no manuscript language or decipherment.\n',encoding='utf8')
(paper/'readiness_audited.md').write_text('Internal methods addendum audited, unsubmitted/unpublished. Human authorship/responsibility, novelty, source redistribution and external review unresolved before submission. Every prior edition unchanged. No native translation or percentage-of-decipherment claim.\n',encoding='utf8')
report='reports/E538_INTERNAL_METHODS_V010_AUDIT_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E538 — Internal methods addendum v0.10 audited

The new edition explains the difference between a useful language prior, complete recovery under a supplied encoding rule, dictionary-dependent ambiguity and manuscript interpretation. It preserves the hard contextual failure alongside weaker frozen validation success. It records the supplied-unit two-key result, structural explanation, larger-dictionary16-key set and independent enumeration that resolves the original audit gap without editing the timeout. No language, key, sounds, meanings or decipherment of Voynich is established.

All1001inherited definitions remain unchanged; {a['new_claims']}new exact source-bound claims / {a['numeric_displays']}numeric displays and {a['local_links']}local links pass the internal audit. One generated scientific figure is visually checked; its exact points and conditional supplied-rule/dictionary scope are independently verified. The draft readiness and earlier editions remain intact, with separate audited status files. Selected inputs freshly hashed, not a fresh whole-archive byte audit. No new text/corpus evaluation, model fitting, native/source image view, GPU/Azure, external replication, publication or researcher contact. Physical storage guards close cleanly.

The paper is internal, unsubmitted and unpublished. Human responsibility/authorship, novelty, source redistribution and external review remain unresolved. Continue research after this editorial milestone; independent physical writing-unit and semantic evidence are the next need.

## Plain-language explanation

**Question.** What do the recent successes and failures actually mean for decipherment?

**Approach.** The paper separates the help supplied in each test and checks every new number against saved results.

**Findings.** Knowing the grouping rule can make a known test much more solvable, yet multiple answers remain. Larger word lists permit more answers. A language score can recognize patterns while preferring a wrong key.

**Limitations.** The test construction is known; Voynich's mechanism is not. These are better tools and clearer limits, not a reading of the manuscript or outside expert review.

**Next step.** Verify exact TRAIN image identity and annotation coordinates, then investigate physical writing units and independently associated picture inscriptions.

[Paper](../papers/component_cipher_controls/v0.10/manuscript.md), [claim ledger](../papers/component_cipher_controls/v0.10/claim_table.md), [figure](../papers/component_cipher_controls/v0.10/figures/dictionary_superset_ambiguity.png), [audit](../results/E538/v1/independent_paper_audit.json).
''',encoding='utf8')
dump(Path('results/E538/retention_validation.json'),dict(status='pass_internal_methods_v010',inherited_claims=1001,new_claims=a['new_claims'],generated_figure_views=1,native_or_source_views=0,published=False,external_replication=False,native_decipherment=False))
print(dict(sealed=seal('E538',report,'E538 internalv0.10 audited:1001inherited/38newclaims,38displays, onegeneratedfigure; supplied-rule recovery versus context/dictionary limits, originaltimeouts preserved. Unpublished, no native decipherment.', [q.as_posix() for q in paper.rglob('*') if q.is_file()], 'Retrospective internal methods synthesis with exact claims and generated figure; no new native evidence',bindings)))
