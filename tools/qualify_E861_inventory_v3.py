from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,now
from tools.E861_inventory_exceptions import known_current_mismatch as accept
out=R/'results/E861/v1/inventory_qualification_v3';out.mkdir();case=dict(raw_name='SYNTHETIC.bin',resolved_path=(out/'SYNTHETIC.bin').as_posix(),declared_hash='sha256=SYNTHETIC',declared_size='1',current_bytes=2,current_SHA256='a'*64,kind='SYNTHETIC size mismatch');args=[case[k] for k in ['raw_name','resolved_path','declared_hash','declared_size','current_bytes','current_SHA256']];assert accept(*args,[case])=='KNOWN_RECORD_MISMATCH_CURRENT_BYTES_ONLY';cases=['exact_tuple']
for index in range(6):
 bad=args.copy();bad[index]=(bad[index]+1) if isinstance(bad[index],int) else bad[index]+'x'
 try:accept(*bad,[case])
 except ValueError:cases.append('changed_field_'+str(index))
 else:raise AssertionError(index)
for exceptions in [[],[case,copy.deepcopy(case)]]:
 try:accept(*args,exceptions)
 except ValueError:cases.append('missing_or_duplicate_'+str(len(exceptions)))
 else:raise AssertionError(exceptions)
write('results/E861/v1/inventory_qualification_v3/qualification.json',dict(utc=now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,no_real_package_payload_reads_or_target_imports=True));print(json.dumps(dict(status='PASS',cases=len(cases))))
