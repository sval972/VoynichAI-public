from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
source='results/E988/v1/prebuild_v2/freeze_E988.py';s=(R/source).read_text(encoding='utf8').replace('E988','E989')
s=s.replace("io.BASE+'/math_qualification.json'","'results/E988/v1/math_qualification.json'")
s=s.replace("'registration','math_qualification','code_preparation'","'registration','release_classification_qualification','code_preparation'")
needle="for p,h in math['algorithm_bindings'].items():assert io.sha(p)==h,p"
assert needle in s;s=s.replace(needle,needle+"\nclassification_q=io.read(io.BASE+'/release_classification_qualification.json');assert classification_q['status']=='PASS'and classification_q['invalid_active_tool_code_refused']and classification_q['invalid_archived_python_retained_and_hashed_without_parse_or_execution']and classification_q['all_original_owned_bytes_unchanged']and classification_q['classification_source_SHA256']==io.sha('tools/E989_release_classification.py')")
needle="for p in paths:\n if p.endswith('.py'):ast.parse(io.local(p).read_bytes().decode())"
assert needle in s;s=s.replace(needle,"from tools.E989_release_classification import classify\nclasses=classify(paths,R);assert set(classes['active_executable_code_paths'])|set(classes['inert_hashed_artifact_paths'])==paths and not(set(classes['active_executable_code_paths'])&set(classes['inert_hashed_artifact_paths']))\nassert classes['bindings']=={p:io.sha(p)for p in paths}")
needle="bindings={p:io.sha(p)for p in sorted(paths)},local_input_hash_bindings="
assert needle in s;s=s.replace(needle,"bindings=classes['bindings'],active_executable_code_paths=classes['active_executable_code_paths'],inert_hashed_artifact_paths=classes['inert_hashed_artifact_paths'],invalid_archived_data_preserved_not_AST_parsed=True,local_input_hash_bindings=")
ast.parse(s);(R/'tools/freeze_E989.py').open('xb').write(s.encode())
write('data/metadata/E989_freeze_preparation.json',dict(utc=now(),template=dict(path=source,sha256=sha(source)),new_freeze_SHA256=sha('tools/freeze_E989.py'),qualified_archive_data_and_executable_module_classes_required=True,prior_E988_failed_freeze_not_rerun=True,no_actual_source_computation=True))
print('E989 new freeze uses qualified active-tools-only AST and hashes immutable archives as data; no original E988retry.')
