from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E479_preregistration.json');f=load('data/metadata/E479_completed_build_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E479_PAPER_BUILD');check_guard('E479_PAPER_AUDIT')
a=load('results/E479/v1/independent_paper_audit.json');assert a['status']=='pass'
report='reports/E479_INTERNAL_METHODS_V08_AUDIT_COMPLETE.md'
Path(report).write_text('''# E479 — Internal v0.8 addendum audit complete

The addendum passes its internal new-claim, inherited-definition, figure and citation checks:936inherited definitions unchanged,35new source-bound claims,37numeric manuscript displays and976local links. The one generated figure was visually checked; both denominators and all labels are readable. No source image was viewed.

The paper documents false unanimous readings from censored key lists and the failed native raw-context reader transfer. These are methods findings and negative controls, not a manuscript decipherment or language identification. Prior paper editions, failed results and the original E475 report with its corrected explanatory edition remain preserved.

This is a scoped fresh selected-input audit, not another full historical byte scan, external replication, peer review or publication. The paper remains internal, unsubmitted and unpublished; human responsibility, authorship, novelty, source redistribution and external review remain unresolved.

## Plain-language explanation

**Question.** Is the paper's explanation supported by the saved experiments?

**Approach.** We checked every new exact claim, preserved the older definitions, verified links and inspected the generated chart.

**Findings.** The checks pass. The clearest warning is that an incomplete list of keys can agree on a wrong word.

**Limitations.** Internal checking does not replace independent expert review or establish a manuscript reading.

**Next step.** Continue experiments that seek independently grounded writing units and picture/text anchors, keeping these inference limits explicit.

[Manuscript](../papers/component_cipher_controls/v0.8/manuscript.md), [claim table](../papers/component_cipher_controls/v0.8/claim_table.md), [audit](../results/E479/v1/independent_paper_audit.json), [original build report](E479_INTERNAL_METHODS_V08_REPORT.md).
''',encoding='utf8')
dump(Path('results/E479/retention_validation.json'),dict(status='pass_internal_addendum',
 inherited_claims=936,new_claims=35,generated_figure_views=1,source_views=0,
 published=False,external_replication=False,native_decipherment=False))
paths=['tools/seal_E479_paper.py','reports/E479_INTERNAL_METHODS_V08_REPORT.md']
paths += [v.as_posix() for v in Path('papers/component_cipher_controls/v0.8').rglob('*') if v.is_file()]
print(dict(sealed=seal('E479',report,
 'E479 internal v0.8 addendum passes936inherited/35new claim,37display,976link and generated-figure audits. False partial consensus and failed native transfer retained; unpublished, no decipherment.',
 paths,'Retrospective internal methods addendum, scoped exact claims and generated figure only',bindings)))
