"""Derive qualified one-request scaffold with an explicitly weaker identity gate."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E837_io.py','E837_preflight_v2.py','run_E837_v2.py','run_E837_network_authorized_v2.py','audit_E837_v2.py','qualify_E837_v2.py','qualify_E837_driver_v2.py','run_E837_final_v2.py','freeze_E837_v2.py']
for name in names:
 s=(R/'tools'/name).read_text().replace('E837','E838').replace('_v2.py','.py').replace('E838_v2','E838').replace('E838_preflight_v2','E838_preflight').replace('E838_qualification_v2','E838_qualification_v1').replace('run_E838_v2','run_E838').replace('audit_E838_v2','audit_E838').replace('VoynichAI bounded morphology PDF acquisition','VoynichAI bounded known preprint PDF acquisition').replace('qualification_v2','qualification').replace('2097152','8388608')
 if name=='qualify_E837_driver_v2.py':
  start=s.index("assert p.SIZE==");end=s.index('def receipt():',start)
  s=s[:start]+"assert p.CAP==8388608 and p.URL=='https://arxiv.org/pdf/2609.20835v1';cases.append('actual-registered-cap-URL')\ngood=b'%PDF-1.4\\nSYNTHETIC SOURCE-FREE BYTES\\n%%EOF\\n'\n"+s[end:]
  s=s.replace("'CHECKSUM_MATCHED_PDF_ENTITY_ONLY'","'NOMINAL_PDF_ENTITY_ONLY'")
  s=s.replace("[('MD5',good.replace(b'SYNTHETIC',b'synthetic')),('size',good+b'x'),('cap',b'x'*(p.CAP+1))]","[('trailing-nonwhite',good+b'x'),('cap',b'x'*(p.CAP+1)),('empty',b'')]")
  s=s.replace(" p.MD5=q.MD5=hashlib.md5(b).hexdigest();check",' check').replace("p.MD5=q.MD5=hashlib.md5(good).hexdigest()\n",'')
  s=s.replace(";p.SIZE=q.SIZE=len(b);p.MD5=q.MD5=hashlib.md5(b).hexdigest();check",';check').replace('p.SIZE=q.SIZE=len(good);','')
  s=s.replace("check('positive',receipt(),good,True)","check('positive',receipt(),good,True)\ncheck('changed-interior-no-external-hash-oracle',receipt(),good.replace(b'SYNTHETIC',b'synthetic'),True)")
  s=s.replace("'bad_MD5'","'interior_bytes'").replace("'bad_size'","'trailing_nonwhite'").replace("==(mode=='good')","==(mode in ['good','interior_bytes'])").replace('fixture_size_MD5_injected_not_source_fitted=True','no_external_hash_oracle_invented=True')
 if name=='freeze_E837_v2.py':
  s=s.replace(" and reg['expected_size']==p.SIZE and reg['expected_md5']==p.MD5"," and reg['byte_cap']==p.CAP")
  s=s.replace('experiments/E838_EXACT_MORPHOLOGY_PDF_ACQUISITION_PROTOCOL.md','experiments/E838_KNOWN_PASTICHE_PDF_ACQUISITION_PROTOCOL.md').replace("registration_commit='0d190c97a'","registration_commit='884be8aaf'")
 dest=name.replace('E837','E838').replace('_v2.py','.py')
 with (R/'tools'/dest).open('x',encoding='utf8') as f:f.write(s)
print('E838 scaffold generated; no request or source reading.')
