from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E982_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E975_io.py','E975_driver.py','E975_worker.py','E975_actual_driver_entry.py','build_E975_OP.py','final_E975.py','issue_E975_launch_permit.py','qualify_E975_outer.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E975','E982')
 if name=='E975_io.py':
  s=s.replace("SOURCE='data/metadata/E982_spec.json'","SOURCE='data/metadata/E982_source_spec.json'")
  s=s.replace('from tools.E844_io import read,decode,owned,WORKER','from tools.E844_io import read,decode,owned,WORKER\nfrom tools.E982_runtime import snapshot')
  s=s.replace("for f in read(FREEZE)['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']","assert snapshot()==read(FREEZE)['selected_runtime_snapshot']\n assert sha('results/E981/v1/independent_audit.json')=='8c6ed215447530955b1b39be4520fdac7d587050b08b1fefea1fe66af305aa3b'\n assert not local('results/E981/v1/reading/return.json').exists()")
 if name=='E975_driver.py':
  s=s.replace("P1='OWNED_STDLIB_NOREDIRECT_CONTROL_PASS'if pred else'OWNED_STDLIB_NOREDIRECT_CONTROL_NOT_ESTABLISHED'","P1='OPAQUE_ARCHIVE_BYTE_INTEGRITY_ONLY'if pred else'PROVIDED_MEMBER_COUNT_NOT_AS_EXPECTED'")
  s=s.replace('owned_virtual_transport_not_source_network','opaque_source_bytes_DEVELOPMENT_not_text_or_corpus_admission')
 if name=='E975_worker.py':
  s=s.replace('import sys,os','import sys,os,zipfile,zlib')
  s=s.replace('E982_redirect_A','E982_integrity_A').replace('E982_redirect_B','E982_integrity_B')
  s=s.replace('p=inspect_problem(io.read(source));',"p=inspect_problem(io.read(source),dest.removesuffix('.json')+'_bodies');")
  s=s.replace('except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):', 'except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,OSError,EOFError,zipfile.BadZipFile,zlib.error):')
  s=s.replace('UNSUPPORTED_OWNED_PROBLEM','UNSUPPORTED_OR_DAMAGED_ARCHIVE')
  s=s.replace('local label actor ended; no labels displayed or payload accessed.','opaque byte-integrity actor ended; no member text decoded or displayed.')
 if name=='build_E975_OP.py':s=s.replace('no_source_or_pixel_request=True','no_network_or_decompression_yet=True')
 if name=='final_E975.py':s=s.replace('no names displayed or pixels opened.','no body text decoded or displayed.')
 if name=='issue_E975_launch_permit.py':s=s.replace('local inventory predicate','local byte-integrity evaluation')
 if name=='qualify_E975_outer.py':
  s=s.replace("('narrow',False)","('count',False)")
 ast.parse(s);(R/'tools'/name.replace('E975','E982')).open('xb').write(s.encode())
s=(R/'tools/E975_runtime.py').read_bytes().decode()if(R/'tools/E975_runtime.py').exists()else ''
# Stable selected descriptors use the already-qualified file/built-in identity helper.
write('data/metadata/E982_code_preparation.json',dict(utc=now(),templates={('tools/'+n):sha('tools/'+n)for n in names},independent_readers='Python ZipFile / native bsdtar libarchive',no_decompression_yet=True,pre_registration_v1_failed_on_wrong_existing_JSON_level_before_any_write=True,registration_v2_preserves_v1=True,flat_safe_ASCII_interpreted_as_letters_digits_space_underscore_hyphen_dot_to_preclude_native_pattern_matching=True))
print('E982 immutable-controller framework prepared; no archive member decompression.')
