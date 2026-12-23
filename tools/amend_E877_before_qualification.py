"""Prospective edits only; original E875 code/results remain untouched."""
from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
changes=[]
def edit(name,old,new):
 p=R/'tools'/name;s=p.read_text(encoding='utf8');assert s.count(old)==1,(name,old);s=s.replace(old,new);ast.parse(s);p.write_text(s,encoding='utf8');changes.append(name)
edit('E877_runtime.py',"supported=kind in [str,int,bool,type(None)]","supported=isinstance(version,str) or kind in [int,bool,type(None)]")
edit('E877_runtime.py',"kind is str and version==expected","isinstance(version,str) and str(version)==expected")
edit('E877_runtime.py',"else version if supported else None","else str(version) if isinstance(version,str) else version if supported else None")
edit('E877_reference_checks.py',"row['version_attribute_type']=='builtins.str'","isinstance(row['version_attribute_type'],str) and bool(row['version_attribute_type'])")
edit('E877_admission.py',"row['version_attribute']==target['version']","type(row['version_attribute'])is str and bool(row['version_attribute_type']) and row['version_attribute']==target['code_version_expectation']")
edit('E877_admission.py',"row['metadata_version']==target['version'] and row['path']","row['metadata_version']==target['version'] and row['code_version_expectation']==target['code_version_expectation'] and row['path']")
edit('E877_admission.py',"return dict(positive=all(gates.values()),gates=gates,", "gates['exact_null_sink_evidence']=q['null_sink_evidence_valid']\n return dict(positive=all(gates.values()),gates=gates,")
edit('E877_reference_checks.py'," good=bool(value['runtime_probes_completed']", " from tools.E877_null_sink import independently_valid\n null_ok=independently_valid(value['null_sink_initial']) and all(r['original_literal']in ['nul','NUL','\\\\\\\\.\\\\NUL'] and r['canonical']=='\\\\\\\\.\\\\NUL' and independently_valid(r['evidence']) for r in value['allowed_null_opens'])\n good=bool(null_ok and value['runtime_probes_completed']")
edit('E877_reference_checks.py',"return dict(expected_distribution_metadata=expected_metadata,","return dict(null_sink_evidence_valid=null_ok,allowed_null_open_count=len(value['allowed_null_opens']),expected_distribution_metadata=expected_metadata,")
edit('E877_fixtures.py',"version='1.0',expected_path=", "version='1.0',code_version_expectation='1.0',expected_path=")
edit('E877_fixtures.py',"version_attribute=p['version'],version_attribute_status='MATCH'", "code_version_expectation=p['code_version_expectation'],version_attribute=p['code_version_expectation'],version_attribute_type='builtins.str',unsupported_value_omitted=False,version_attribute_status='MATCH'")
edit('E877_fixtures.py'," variant=inputs['variant']", " from tools.E877_null_sink import fake_ready\n value.update(null_sink_initial=fake_ready(),allowed_null_opens=[])\n variant=inputs['variant']")
edit('qualify_E877_stages.py',"try:primary(module,target,index)\nexcept ValueError:cases.append('present_version_mismatch_refused')\nelse:raise AssertionError('version')", "row=primary(module,target,index);assert row['version_attribute_status']=='MISMATCH_OR_UNSUPPORTED_TYPE' and row['version_attribute']=='WRONG' and row['version_attribute_type']=='builtins.str';cases.append('present_mismatch_value_type_retained_before_controller_refusal')")
edit('qualify_E877_controls.py',"made=child('cache_make',cache,cache+'/make.json');ordinary=", "made=child('cache_make',cache,cache+'/make.json');io.local(cache+'/poisoned_cache_fixture.pyc.bin').open('xb').write(Path(made['cache_path']).read_bytes());assert io.sha(cache+'/poisoned_cache_fixture.pyc.bin')==made['cache_SHA256'];ordinary=")
edit('E877_reader.py',"v['limits']='Fixed", "v['null_sink']=None if p is None else dict(initial_ready=p['null_sink_initial']['ready'],allowed_open_count=len(p['allowed_null_opens']),reference_valid=q is not None and q['null_sink_evidence_valid'],not_atomic_actual_python_handle_attestation=True)\n v['limits']='Fixed")
write('data/metadata/E877_prospective_amendments.json',dict(utc=now(),before_qualification_or_actual_target_imports=True,changed=sorted(set(changes)),note='String subclass value is serialized as plainstr; concrete original type retained. No exact builtins.str runtime-type assumption, matching original accepted TorchVersion behavior. Float or object attributes are unsupported; no coercion to pass. Separate metadata/code claims remain.',current={p:sha('tools/'+p) for p in sorted(set(changes))}))
print(json.dumps(dict(changed=len(set(changes)))))
