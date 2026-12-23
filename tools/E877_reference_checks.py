from pathlib import Path
import hashlib,os
from email.parser import HeaderParser
from tools import E877_io as io,E877_reference as q
from tools.E874_reference import file_identity
def metadata(reg):
 rows=[]
 for p in reg['profiles']:
  path=Path(p['METADATA_path']);assert path.stat().st_size<=2**21;raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==p['METADATA_SHA256'];h=HeaderParser().parsestr(raw.decode('utf8'));assert len(h.get_all('Name',[]))==len(h.get_all('Version',[]))==1;parts=[];word=''
  for c in h['Name'].lower()+'-':
   if c in '-_.':
    if word:parts.append(word);word=''
   else:word+=c
  assert '-'.join(parts)==p['name'] and h['Version']==p['version'];rows.append(dict(name=p['name'],version=h['Version'],METADATA_SHA256=hashlib.sha256(raw).hexdigest()))
 return rows
def verify_value(value,reg,inventory,out,definition=None):
 index={f['path'].casefold():f for f in inventory['unique_files']};cache={};issues=[]
 def fresh(path):
  path=Path(path).resolve();key=path.as_posix().casefold();entry=index.get(key)
  if entry is None:return dict(path=path.as_posix(),bytes=None,SHA256=None,inventory_match=False,issue='NOT_IN_FROZEN_INDEX_NO_BODY_READ')
  if key not in cache:
   try:
    n,h,_=file_identity(path,entry['bytes']);cache[key]=dict(path=path.as_posix(),bytes=n,SHA256=h,inventory_match=(n==entry['bytes'] and h==entry['SHA256']),issue=None)
   except (OSError,ValueError) as e:cache[key]=dict(path=path.as_posix(),bytes=None,SHA256=None,inventory_match=False,issue=type(e).__name__+':'+str(e))
  return cache[key]
 expected_metadata=metadata(reg);primary=[]
 for i,row in enumerate(value['primary_imports']):
  if i>=len(reg['primary_imports']):issues.append('EXCESS_PRIMARY_ROWS');break
  target=reg['primary_imports'][i];check=fresh(row['path']);present=row['version_attribute_status']!='UNKNOWN_ABSENT';versionok=row['metadata_version']==target['version'] and row['code_version_expectation']==target['code_version_expectation'] and ((not present and row['version_attribute']is None and row['version_attribute_type']is None) or (row['version_attribute_status']=='MATCH' and type(row['version_attribute'])is str and isinstance(row['version_attribute_type'],str) and bool(row['version_attribute_type']) and row['version_attribute']==target['code_version_expectation']));good=row['module']==target['module'] and row['distribution']==target['distribution'] and check['path']==target['expected_path'] and check['inventory_match'] and row['bytes']==check['bytes'] and row['SHA256']==check['SHA256']==target['SHA256'] and versionok;primary.append(dict(module=row['module'],fresh=check,all_exact=good))
 selected=[]
 for row in value['loaded_module_files']:
  if row['kind']=='SELECTED_SITE_FILE':
   check=fresh(row['path']);selected.append(dict(module=row['module'],fresh=check,producer_agrees=row['inventory_match'] and check['inventory_match'] and row['bytes']==check['bytes'] and row['SHA256']==check['SHA256']))
  elif row['kind']=='UNKNOWN_EXTERNAL_FILE':issues.append('UNKNOWN_EXTERNAL_MODULE:'+row['module'])
 if definition is None:
  assets={a['name']:a for a in reg['assets']};asset=assets['open_clip/bpe_simple_vocab_16e6.txt.gz'];raw=Path(asset['path']).read_bytes();definition=q.asset_table(raw,asset['SHA256'],'67603cfda2e032ad77b5f8808af37789d590db664b26df8705d2bf8b3c553fc8')
 expected_tokens=q.encode(reg['synthetic_tokenizer_strings'],definition,reg['tokenizer_context']);tokens=value['tokenizer'];token_match=tokens is not None and tokens['IDs']==expected_tokens and tokens['shape']==[len(expected_tokens),reg['tokenizer_context']] and tokens['dtype']=='torch.int64' and tokens['device']=='cpu' and tokens['model_name']==reg['tokenizer_model_name']
 sf=None;sf_error=None;serialized=value['serialization']
 if serialized is not None:
  try:
   path=out+'/synthetic_probe.safetensors';assert serialized['path']==path;raw=io.local(path).read_bytes();sf=q.safetensors(raw,reg['synthetic_safetensors']);assert serialized['SHA256']==sf['SHA256'] and serialized['bytes']==sf['total_bytes'] and serialized['values']==sf['values'] and serialized['shape']==sf['shape'] and serialized['metadata']==sf['metadata'] and serialized['dtype']=='torch.float32' and serialized['device']=='cpu' and serialized['roundtrip_equal']
  except (OSError,ValueError,AssertionError) as e:sf_error=dict(type=type(e).__name__,message=str(e))
 else:sf_error=dict(type='NOT_RUN',message='No completed producer serialization probe')
 keys={p.casefold() for p in reg['ordered_canonical_sites']};seen_sites=[Path(p).resolve().as_posix() for p in value['actual_sys_path'] if Path(p).resolve().as_posix().casefold()in keys];site_match=seen_sites==reg['ordered_canonical_sites'] and not any('site-packages'in p.lower() and Path(p).resolve().as_posix().casefold()not in keys for p in value['actual_sys_path'])
 complete_primary=len(primary)==len(reg['primary_imports']) and all(r['all_exact'] for r in primary);loaded_ok=bool(selected) and all(r['producer_agrees'] for r in selected) and not issues and value['module_ledger_diagnostic']is None
 from tools.E877_null_sink import independently_valid
 null_ok=independently_valid(value['null_sink_initial']) and all(r['original_literal']in ['nul','NUL','\\\\.\\NUL'] and r['canonical']=='\\\\.\\NUL' and independently_valid(r['evidence']) for r in value['allowed_null_opens'])
 good=bool(null_ok and value['runtime_probes_completed'] and value['diagnostic']is None and value['distribution_metadata']==expected_metadata and complete_primary and loaded_ok and site_match and token_match and sf is not None and sf_error is None and not value['denied_audit_attempts'] and value['source_cache_pyc_count']==0 and value['isolated_no_site_no_bytecode'])
 return dict(null_sink_evidence_valid=null_ok,allowed_null_open_count=len(value['allowed_null_opens']),expected_distribution_metadata=expected_metadata,primary_checks=primary,loaded_selected_checks=selected,issues=issues,site_order_match=site_match,expected_token_IDs=expected_tokens,tokenizer_match=token_match,serialization=sf,serialization_error=sf_error,primary_all_exact=complete_primary,loaded_all_exact=loaded_ok,verification_positive=good,shared_OS_hash_JSON_limits_independence=True,no_target_imports=True,no_third_global_payload_hash_replay=True)
