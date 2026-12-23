from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E508_preregistration.json');f=load('data/metadata/E508_completed_build_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E508/v1/independent_paper_audit.json');assert a['status']=='pass';check_guard('E508_PAPER_BUILD');check_guard('E508_PAPER_AUDIT');paper=Path('papers/component_cipher_controls/v0.9')
(paper/'audit_status.md').write_text('PASS internal exact new-claim, inherited-definition, figure-data/display/link audit. Scoped fresh selected inputs, no fresh global archive scan. Original frozen draft/readiness preserved. Unsubmitted/unpublished; no native decipherment, external replication or peer review.\n',encoding='utf8')
(paper/'readiness_audited.md').write_text('Internal addendum audited, unsubmitted/unpublished. Thirty new claims plus971unchanged inherited definitions; one generated figure checked. Human responsibility/authorship, novelty, source redistribution and external review unresolved. No native language/key/translation. Original draft readiness.md preserved.\n',encoding='utf8')
report='reports/E508_INTERNAL_METHODS_V09_AUDIT_COMPLETE.md';Path(report).write_text(f'''# E508 — Internal methods addendum v0.9 completed and audited

The new edition explains how whole-source dictionary compatibility and near-complete correct readings still fail to identify a key, including a countermodel that preserves the actual target alphabet. It also records the complete conditional native six-word family exclusion and the image-boundary problem in a naive joining feature. No manuscript decipherment, language, sounds or meanings established.

All971inherited claim definitions copied unchanged;{a['new_claims']}new source-bound claims/{a['numeric_displays']}numeric displays and{a['local_links']}local links checked. One standard scientific figure visually reviewed; exact saved data and distinct80key/718position denominators independently verified. Prior v0.8/all earlier editions intact. Frozen draft/readiness files retained; finalized audit/readiness supplied separately. No new source/corpus aggregation, source-pixel view, model inference or protected evaluation in this editorial build.

The paper is retrospective internal synthesis, unsubmitted/unpublished. Selected new inputs freshly verified, not another full historical archive scan or external peer review. Human responsibility/authorship, novelty, source redistribution and external review unresolved. Storage guards clean. No publication or researcher contact.

## Plain-language explanation

**Question.** What do the recent results teach us about a convincing-looking decoding?

**Approach.** The paper connects the known-answer experiments, the completed six-word test and source-image checks. Every new number is tied to saved evidence.

**Findings.** Wrong keys can read almost every known word correctly and agree on wrong words. The fixed manuscript model has no fit. Image borders can also look like writing features to a simple detector.

**Limitations.** These results constrain methods and assumptions. They do not determine Voynich's language or translate it, and internal auditing does not replace independent expert review.

**Next step.** Continue seeking independent contextual, visual and illustration/text constraints, then demand predictions beyond selected examples.

[Manuscript](../papers/component_cipher_controls/v0.9/manuscript.md), [claim ledger](../papers/component_cipher_controls/v0.9/claim_table.md), [figure](../papers/component_cipher_controls/v0.9/figures/dictionary_identifiability.png), [audit](../results/E508/v1/independent_paper_audit.json).
''',encoding='utf8')
dump(Path('results/E508/retention_validation.json'),dict(status='pass_internal_methods_v09',inherited_claims=971,new_claims=30,generated_figure_views=1,source_views=0,published=False,external_replication=False,native_decipherment=False))
paths=[q.as_posix() for q in paper.rglob('*') if q.is_file()];print(dict(sealed=seal('E508',report,'E508 internalv0.9 methods addendum audited:971inherited/30newclaims,30displays/1006local links, onegeneratedfigure. Dictionarynonidentifiability/conditionalnativeclosure, unpublished.',paths,'Retrospective internal methods synthesis, exact selected new claims and generated figure only',bindings)))
