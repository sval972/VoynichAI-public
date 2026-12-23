from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E556_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E556_output_binding.json')['bindings']};verify_bindings(bindings);check_guard('E556_SELECTED_TRAIN_COMPONENT_AVAILABILITY');check_guard('E556_INDEPENDENT_SELECTED_COMPONENT_METADATA_AUDIT');s=load('results/E556/v1/summary.json');a=load('results/E556/v1/independent_selected_component_audit.json');assert a['status']=='pass_selected_metadata_availability' and s['status']=='COMPLETE_SELECTED_COMPONENT_METADATA_SCOPE' and s['component_records']==0 and not s['component_names_requested'] and not s['feature_names_requested'];report='reports/E556_SELECTED_COMPONENT_METADATA_READINESS_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E556 — No component records link to the selected 23 TRAIN graphs

The selected source scope contains zero graph-component records. P1, which predicted at least one component record, fails. P2, which required linked component records before checking features, is NOT_EVALUATED. P3, complete component/feature coverage for every selected graph, fails. Component and feature names were not requested or decoded.

The source schema contains the relevant tables, but that does not establish that their selected rows are populated. The independent audit finds the target COPY section and confirms the zero selected result; this is not a missing-table/parser refusal. The conclusion is restricted to these 23 already observed TRAIN graphs. It says nothing about unselected graphs, unpublished work, or whether the actual handwriting has physical components.

Three fixtures verify that excluded poison stays undecoded, selected poison refuses, and an explicitly empty target returns zero rows. Only selected graph IDs were allowed before decoding component IDs or other fields. The later name and feature stages were skipped because no component links existed. The independent audit uses separate byte framing, selection and coverage logic, sharing qualified COPY unescape and tar/gzip primitives. No SQL execution, source installation, new pixels, manual views, native words, writer labels or protected values entered the analysis.

These results do not reject H012, the expert paleography study, or a language. They limit what this third-party database supplies for our present purpose. Its category names and rectangles cannot be silently promoted into part masks, ownership labels or primitive-character gold. Even a populated component-name table would need separate physical validation and would not itself locate a part in pixels. Earlier uncertainty and failed tests remain unchanged.

All source versions, outputs and refusals are preserved; storage guards are clean. This was a short local CPU analysis, with no GPU, network or Azure use.

## Plain-language explanation

**Question.** Does the database tell us which stems, loops or crossbars belong to the shapes we inspected?

**Approach.** We followed only the records linked to those 23 permitted training examples, after testing the access filter.

**Findings.** There are no linked component records for these examples. The database has places where such information could be stored, but those places do not provide it here.

**Limitations.** Missing annotation data does not mean the writing lacks parts. It also does not show that no richer data exists elsewhere.

**Next step.** Check primary sources for a richer public annotation release. Meanwhile, keep body ownership and character boundaries uncertain rather than inventing missing labels or quietly changing the failed seed rule.
''',encoding='utf8')
dump(Path('results/E556/retention_validation.json'),dict(status='pass_selected_negative_availability_result',P1=s['P1'],P2=s['P2'],P3=s['P3'],selected_graphs=23,component_records=0,component_or_feature_names_read=False,new_manual_views=0,no_global_absence_or_physical_component_claim=True))
print(dict(sealed=seal('E556',report,'E556 selected23TRAINgraphs have0componentrecords;P1/P3FAIL,P2NOT_EVALUATED. Independent source audit confirms bounded absence; no names/pixels/parts truth or global absence claim.', ['tests/test_selected_component_projection.py'],'Selected TRAIN component metadata availability only, preserving a negative source result without physical or global absence inference',bindings)))
