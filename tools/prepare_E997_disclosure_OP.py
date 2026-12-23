from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
folder=R/'results/E997/v1/prebuild/generated_initial';folder.mkdir(parents=True,exist_ok=False);changes={'tools/E997_runtime.py':('fixed_little_endian_universal_math_storage_preserved=True','selected_runtime_identity_only_not_full_execution_trace=True'),'tools/build_E997_OP.py':('no_network_or_decompression_yet=True','no_actual_registered_model_or_keys_decoded_yet=True'),'tools/issue_E997_launch_permit.py':('first actual native analysis not started','actual fixed-control language analysis not started')};old={};new={}
for path,(a,b)in changes.items():
 p=R/path;source=p.read_bytes();(folder/p.name).open('xb').write(source);old[path]=sha(path);s=source.decode();assert a in s;s=s.replace(a,b);ast.parse(s);p.write_bytes(s.encode());new[path]=sha(path)
write('data/metadata/E997_prebuild_disclosure.json',dict(utc=now(),initial_generated_framework_bindings_preserved_in_archive=True,initial_bindings=old,current_bindings=new,scope_specific_labels_corrected_before_stage_manifest_or_freeze=True,no_algorithm_input_cap_or_prediction_change=True,no_actual_old_control_or_native_input_decoded=True))
print('E997 prebuild scope/runtime labels clarified; initial generated versions retained, no scientific change.')
