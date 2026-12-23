from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E984_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E982_io.py','E982_driver.py','E982_worker.py','E982_actual_driver_entry.py','build_E982_OP.py','final_E982.py','issue_E982_launch_permit.py','qualify_E982_outer.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E982','E984')
 if name=='E982_io.py':
  needle="assert not local('results/E981/v1/reading/return.json').exists()";assert needle in s
  s=s.replace(needle,needle+"\n for path,h in read(REG)['local_input_hash_bindings'].items():assert sha(path)==h,path\n old=read('data/metadata/E983_process_partial.json');assert all(not local(path).exists()for path in old['original_missing_paths'])")
 if name=='E982_driver.py':
  needle="P1='OPAQUE_ARCHIVE_BYTE_INTEGRITY_ONLY'if pred else'PROVIDED_MEMBER_COUNT_NOT_AS_EXPECTED'";assert needle in s;s=s.replace(needle,"P1=projection['P1']")
  s=s.replace(',stem,20)',',stem,180)').replace('opaque_source_bytes_DEVELOPMENT_not_text_or_corpus_admission','local_historical_pair_DEVELOPMENT_not_native_or_physical_abbreviation_evidence')
 if name=='E982_worker.py':
  s=s.replace('E984_integrity_A','E984_align_A').replace('E984_integrity_B','E984_align_B').replace("dest.removesuffix('.json')+'_bodies'","dest.removesuffix('.json')+'_diagnostics.json'")
  s=s.replace('UNSUPPORTED_OR_DAMAGED_ARCHIVE','LOCAL_INPUT_OR_ALIGNMENT_CONTRACT_REFUSAL').replace('opaque byte-integrity actor ended; no member text decoded or displayed.','local scalar-alignment actor ended; no source text human-displayed.')
 if name=='final_E982.py':s=s.replace('limit=60','limit=450')
 if name=='qualify_E982_outer.py':s=s.replace("('count',False)","('censored',None)")
 ast.parse(s);(R/'tools'/name.replace('E982','E984')).open('xb').write(s.encode())
s=(R/'tools/prepare_E982_owned_presentation_OP.py').read_bytes().decode().replace('E982','E984');ast.parse(s);(R/'tools/prepare_E984_owned_presentation_OP.py').open('xb').write(s.encode())
write('data/metadata/E984_code_preparation.json',dict(utc=now(),templates={('tools/'+n):sha('tools/'+n)for n in names},independent_row_and_antidiagonal_exact_DP=True,raw_ignored_cache_checked_separately_not_release_staged=True,no_actual_source_UTF8_alignment_yet=True))
print('E984 local independent exact alignment/controller framework prepared, no actual alignment analysis.')
