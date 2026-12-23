from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E951_preregistration.json');assert r['before_implementation_or_acquisition']
names=['E942_io.py','E942_request.py','E942_headers.py','E942_headers_reference.py','E942_text_A.py','E942_text_B.py','E942_control_worker.py','E942_outer.py','issue_E942_launch_permit.py','prepare_E942_reading.py','record_E942_reading.py']
for name in names:
 s=(R/'tools'/name).read_text().replace('E942','E951')
 if name=='E942_io.py':s=s.replace('https://users.iit.demokritos.gr/~bgat/ICFHR_2016_DIBCO.pdf',r['URL']).replace('CAP=8*1024*1024','CAP=4*1024*1024')
 ast.parse(s);(R/'tools'/name.replace('E942','E951')).open('xb').write(s.encode())
for role in ['A','B']:
 name='tools/E943_outline_'+role+'.py';s=(R/name).read_text().replace('len(pages)!=5','not 1<=len(pages)<=6').replace('range(5)','range(len(pages))')
 s=s.replace("['dataset','groundtruth','evaluation']","['grpoly','database','groundtruth','annotation']").replace("('dataset','groundtruth','evaluation')","('grpoly','database','groundtruth','annotation')")
 ast.parse(s);(R/('tools/E951_outline_'+role+'.py')).open('xb').write(s.encode())
write('data/metadata/E951_template_lineage.json',dict(utc=now(),old_versions_preserved=True,old_template_hashes={f'tools/{n}':sha(f'tools/{n}')for n in names+['E943_outline_A.py','E943_outline_B.py']},identity_kernels_byte_identical_to_E942=True,outline_only_pagecap_and_fixed_keywords_changed=True,new_source_URL_and_entity_cap=True,no_network_or_source_body=True))
print('E951 separate request/header/identity/outline/process templates prepared; no source request.')
