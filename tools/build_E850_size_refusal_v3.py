from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E850_entity_hash_v2.py').read_text(encoding='utf8')
old="  hashes=q.digest(r['body_path'],stem);nominal=q.signature(b,a['kind']);ready=len(b)==a['expected_size'] and hashes['MD5']==a['expected_MD5'] and hashes['SHA1']==a['expected_SHA1'] and nominal;reason='DECLARED_FILE_BYTES_ONLY' if ready else 'DECLARED_IDENTITY_OR_SIGNATURE_NOT_READY'"
new="""  nominal=q.signature(b,a['kind'])
  if len(b)!=a['expected_size']:reason='DECLARED_SIZE_NOT_READY'
  elif not nominal:reason='NOMINAL_SIGNATURE_NOT_READY'
  else:
   hashes=q.digest(r['body_path'],stem);ready=hashes['MD5']==a['expected_MD5'] and hashes['SHA1']==a['expected_SHA1'];reason='DECLARED_FILE_BYTES_ONLY' if ready else 'DECLARED_IDENTITY_OR_SIGNATURE_NOT_READY'"""
assert old in s;s=s.replace(old,new)
with (R/'tools/E850_entity_hash_v3.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
for name in ['E850_entity_hash_worker','run_E850','E850_verify']:
 s=(R/f'tools/{name}_v2.py').read_text(encoding='utf8').replace('E850_entity_hash_v2','E850_entity_hash_v3').replace('E850_entity_hash_worker_v2','E850_entity_hash_worker_v3')
 with (R/f'tools/{name}_v3.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
s=(R/'tools/qualify_E850_v2.py').read_text(encoding='utf8').replace('tools.run_E850_v2 import','tools.run_E850_v3 import').replace('tools.E850_verify_v2 import','tools.E850_verify_v3 import').replace("OUT=io.BASE+'/qualification/v2'","OUT=io.BASE+'/qualification/v3'").replace("qualified_version='v2_NATIVE_CERTUTIL'","qualified_version='v3_NATIVE_CERTUTIL_SIZE_REFUSAL'")
old=" path=OUT+f'/binary_fixture_{i}.bin';io.local(path).open('xb').write(b);h=q.digest(path,OUT+f'/Certutil_digest_{i}');assert h==p.digests(b);cases.append('actual-independent-native-Certutil-binary-digest-'+str(i))"
new=""" path=OUT+f'/binary_fixture_{i}.bin';io.local(path).open('xb').write(b)
 if not b:
  try:h=q.digest(path,OUT+f'/Certutil_digest_{i}')
  except ValueError:
   terminal=io.read(OUT+f'/Certutil_digest_{i}_md5_terminal.json');assert terminal['child_ended'] and terminal['returncode']!=0 and not terminal['timeout'];empty_native_outcome=dict(result='REFUSED_ZERO_BYTE_FIXTURE_FAIL_CLOSED',returncode=terminal['returncode'])
  else:
   assert h==p.digests(b);empty_native_outcome=dict(result='CORRECT_EMPTY_PRIMITIVE_HASH_STILL_NOT_SOURCE_ADMISSION')
  cases.append('empty-file-native-outcome-recorded-never-source-admitted')
 else:
  h=q.digest(path,OUT+f'/Certutil_digest_{i}');assert h==p.digests(b);cases.append('actual-independent-native-Certutil-positive-binary-digest-'+str(i))"""
assert old in s;s=s.replace(old,new)
s=s.replace("'checksum_bad','partial','missing'","'checksum_bad','empty200','partial','missing'")
s=s.replace(" if mode=='partial':steps=[(a['initial_URL'],200,[],body_fixtures[asset])]"," if mode=='partial':steps=[(a['initial_URL'],200,[],body_fixtures[asset])]\n if mode=='empty200':steps=[(a['initial_URL'],200,[],b'')]")
s=s.replace("'redirect_limit','checksum_bad','partial']:assert","'redirect_limit','checksum_bad','empty200','partial']:assert")
s=s.replace("  stages.append(dict(mode=mode,P0=value['P0'],P1=value['P1'],GET_intents=value['GET_intents_started']))","  if mode=='empty200':assert value['analyses'][0]['actual_hashes']is None and value['analyses'][0]['reason']=='DECLARED_SIZE_NOT_READY'\n  stages.append(dict(mode=mode,P0=value['P0'],P1=value['P1'],GET_intents=value['GET_intents_started']))")
s=s.replace('actual_native_Certutil_binary_digest_cases=4','actual_native_Certutil_positive_binary_digest_cases=3,empty_native_outcome=empty_native_outcome').replace('native_Certutil_digest_cases=4','native_Certutil_positive_digest_cases=3')
with (R/'tools/qualify_E850_v3.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
