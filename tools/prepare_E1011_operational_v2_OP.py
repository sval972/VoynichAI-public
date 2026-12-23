from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
assert not (R/'results/E1011/v1/launch_permit.json').exists() and not (R/'results/E1011/v1/run').exists()
replacements={
 'tools/E1011_common.py':[('E1011_code_freeze.json','E1011_code_freeze_v2.json'),('OP_E1011_launch_gate_v1','OP_E1011_launch_gate_v2')],
 'tools/E1011_worker.py':[('E1011_common as io','E1011_common_v2 as io')],
 'tools/E1011_driver.py':[('E1011_common as io','E1011_common_v2 as io'),('tools/E1011_worker.py','tools/E1011_worker_v2.py')],
 'tools/E1011_lifecycle.py':[('E1011_common as io','E1011_common_v2 as io'),('OP_E1011_freeze_v1','OP_E1011_freeze_v2'),("assert io.read('data/metadata/E1011_release_qualification_v2.json')['status']=='PASS';io.guard('OP_E1011_release_qualification_v2')","assert io.read('data/metadata/E1011_operational_v2_qualification.json')['status']=='PASS';io.guard('OP_E1011_operational_v2_qualification_v1')"),("for p,h in io.read('data/metadata/E1011_release_qualification_v2.json')['bindings'].items():assert io.sha(p)==h","for p,h in io.read('data/metadata/E1011_operational_v2_qualification.json')['bindings'].items():assert io.sha(p)==h"),("tracked=subprocess.run(['git','ls-files','-z','--']+paths,cwd=io.R,capture_output=True,check=True).stdout.decode().split('\\0');assert set(paths)<=set(tracked)\n subprocess.run(['git','diff','--quiet','HEAD','--']+paths,cwd=io.R,check=True)","from tools.E1011_git_batches import verify_committed\n verify_committed(paths)")]
}
changes=[]
for original,pairs in replacements.items():
 s=(R/original).read_text()
 for old,new in pairs:assert old in s,(original,old);s=s.replace(old,new)
 dest=original[:-3]+'_v2.py';(R/dest).open('x',encoding='utf8',newline='\n').write(s);changes.append(dict(original=original,original_SHA256=sha(original),new=dest,new_SHA256=sha(dest),literal_replacements=pairs))
for name,method in [('freeze_E1011_v2','freeze'),('issue_E1011_launch_v2','launch'),('prepare_E1011_reading_v2','prepare'),('record_E1011_reading_v2','record'),('close_E1011_v2','close')]:
 (R/'tools'/(name+'.py')).open('x',encoding='utf8',newline='\n').write("from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1011_lifecycle_v2 import "+method+'\n'+method+'()\n')
write('data/metadata/E1011_operational_release_v2_preparation.json',dict(utc=now(),reason='WinError206 in pre-source original launch gate, no permit/actual actors; preserve original failed gate, batch read-only verification in prospective version',changes=changes,scientific_parser_files_unchanged={p:sha(p) for p in ['tools/E1011_parser_A.py','tools/E1011_parser_B.py']},addendum_SHA256=sha('experiments/E1011_PRE_SOURCE_OPERATIONAL_RELEASE_V2_ADDENDUM.md')))
print('Prospective v2 operational copies prepared; original frozen paths unchanged.')
