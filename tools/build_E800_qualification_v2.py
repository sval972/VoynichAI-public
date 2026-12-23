from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];dest=R/'logs/code_archives/E800_before_qualification_v2';dest.mkdir(parents=True,exist_ok=False)
files=['tools/E800_io.py','tools/E800_contract.py','tools/E800_reference.py','tools/E800_container.py','tools/run_E800.py','tools/audit_E800.py','tools/qualify_E800.py','tools/qualify_E800_driver.py'];bindings={}
for p in files:
    b=(R/p).read_bytes();out=dest/Path(p).name
    with out.open('xb') as f:f.write(b)
    bindings[p]=dict(sha256=hashlib.sha256(b).hexdigest(),archive=out.relative_to(R).as_posix())
def new(name,source):
    with (R/name).open('x',encoding='utf8') as f:f.write(source)
auditor=(R/'tools/audit_E800.py').read_text();assert "enc==['no']" in auditor
new('tools/audit_E800_v2.py',auditor.replace("enc==['no']","len(enc)==1 and enc[0].strip()=='no'"))
driver=(R/'tools/qualify_E800_driver.py').read_text().replace('tools.audit_E800 as auditor','tools.audit_E800_v2 as auditor').replace("OUT='results/E800/v1/qualification'","OUT='results/E800/v1/qualification_v2'").replace("'results/E800/v1/qualification.json'","'results/E800/v1/qualification_v2.json'")
start=driver.index("            source=a['source_path'];command=");end=driver.index("            if result['returncode']==0:",start)
driver=driver[:start]+'''            source=a['source_path'];(root/'tools').mkdir(exist_ok=True)
            (root/'tools/E800_container.py').write_bytes((R/'tools/E800_container.py').read_bytes())
            command=[io.BUNDLED,'-X','utf8','tools/E800_container.py',source,io.BASE+'/container.json']
            result=io.owned(command,io.BASE+'/container_child',30);io.write(io.BASE+'/container_supervisor.json',result)
'''+driver[end:]
driver=driver.replace('synthetic_production_command_annotation=True','actual_production_command_form_with_hash_identical_fixture_script=True')
new('tools/qualify_E800_driver_v2.py',driver)
wrapper=(R/'tools/qualify_E800.py').read_text().replace('qualification/','qualification_v2/').replace("'results/E800/v1/qualification'","'results/E800/v1/qualification_v2'").replace('tools/qualify_E800_driver.py','tools/qualify_E800_driver_v2.py')
new('tools/qualify_E800_v2.py',wrapper)
for name in ['tools/run_E800.py','tools/run_E800_final.py']:
    text=(R/name).read_text();(R/name).write_text(text.replace('tools/audit_E800.py','tools/audit_E800_v2.py'),encoding='utf8')
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_source=True,original_files=bindings,failed_guard='logs/storage_resume_2026_10_03/E800_qualification_v1_guard.json',source_request_performed=False,bug='Poppler encrypted-status CRLF value compared without strip in final checker',old_failed_results_unchanged=True,v2_qualifies_actual_relative_command_with_identical_fixture_script=True)
with (R/'data/metadata/E800_pre_data_qualification_correction_v2.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print('E800 v1 code/failed qualification preserved; v2 code prepared before any source request')
