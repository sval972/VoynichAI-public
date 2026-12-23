from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E401_preregistration.json');verify_bindings(reg['bindings'])
for tag in ['E401_metadata_roles_producer_v1','E401_metadata_roles_independent_v1']:check_guard(tag)
a=load('results/E401/v1/independent_validation.json');assert a['status']=='pass' and a['role_counts']==dict(TRAIN=70,VAL=5,FINAL=5) and a['pilot_rows']==32 and a['protected_labels_images_and_native_closed'];assert load('results/E401/v1/fixture_test_receipt.json')['test_count']==7
report='reports/E401_CATMUS_METADATA_ROLES_REPORT.md';t=Path(report).read_text(encoding='utf8');assert all('**'+k+'.**' in t for k in ['Question','Approach','Findings','Limitations','Next step'])
dump(Path('results/E401/retention_validation.json'),dict(status='pass',literal_source_roles_and_all_row_indices_retained=True,metadata_only_access=True,selected_train_rows=32,protected_VAL_rows=5,protected_FINAL_rows=5,no_labels_images_or_native_exposure=True,no_page_writer_independence_claim=True,source_directory_and_gen_split_distinguished=True))
bindings=dict(reg['bindings']);bindings['data/metadata/E401_preregistration.json']=sha('data/metadata/E401_preregistration.json')
note='E401 metadata-only allocation:P1/P4 PASS, P2 READY, P3 page/writer independence UNKNOWN. Exact TRAIN-directory file has 70 TRAIN/5 VAL/5 FINAL column roles; all80 immutable IDs and first32 TRAIN pilot indices preserved. Seven fixtures/independent literal audit/clean guards; no text/images/native exposure. Next frozen TRAIN-only CPU extraction/optimization pilot, protected values excluded.'
print(dict(status='sealed',paths=seal('E401',report,note,['tests/test_E401_source_roles.py'],'Metadata-only allocation and source-role distinction before training labels/images',bindings)))
