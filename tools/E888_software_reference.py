"""Fresh selected-file/metadata checks without target imports or weight loading."""
from pathlib import Path
from tools.E883_reference_checks import metadata
from tools.E874_reference import file_identity
from tools.E877_null_sink import independently_valid
def verify(value,reg,inventory,cache=None):
 index={r['path'].casefold():r for r in inventory['unique_files']};cache={} if cache is None else cache;issues=[]
 def fresh(path):
  p=Path(path).resolve();key=p.as_posix().casefold();entry=index.get(key)
  if entry is None:return dict(path=p.as_posix(),bytes=None,SHA256=None,match=False)
  if key not in cache:
   try:n,h,_=file_identity(p,entry['bytes']);cache[key]=dict(path=p.as_posix(),bytes=n,SHA256=h,match=n==entry['bytes'] and h==entry['SHA256'])
   except (OSError,ValueError):cache[key]=dict(path=p.as_posix(),bytes=None,SHA256=None,match=False)
  return cache[key]
 expected=metadata(reg);primary=[]
 for row,target in zip(value['primary_imports'],reg['primary_imports']):
  f=fresh(row['path']);absent=row['version_attribute_status']=='UNKNOWN_ABSENT';claimok=(absent and row['version_attribute']is None and row['version_attribute_type']is None) or (row['version_attribute_status']=='MATCH' and type(row['version_attribute'])is str and row['version_attribute']==target['code_version_expectation'] and type(row['version_attribute_type'])is str and bool(row['version_attribute_type']))
  primary.append(bool(row['module']==target['module'] and row['distribution']==target['distribution'] and row['path']==target['expected_path']==f['path'] and row['bytes']==target['bytes']==f['bytes'] and row['SHA256']==target['SHA256']==f['SHA256'] and f['match'] and row['metadata_version']==target['version'] and row['code_version_expectation']==target['code_version_expectation'] and claimok))
 selected=[]
 for row in value['loaded_module_files']:
  if row['kind']=='SELECTED_SITE_FILE':
   f=fresh(row['path']);selected.append(bool(f['match'] and row['path']==f['path'] and row['bytes']==f['bytes'] and row['SHA256']==f['SHA256'] and row['inventory_match']is True and row['issue']is None))
  elif row['kind']not in ['built-in','frozen','NONFILE','TOOLING','STDLIB_OR_RUNTIME','NONFILE_OR_ZIP']:issues.append('UNKNOWN_MODULE_CATEGORY')
 keys={p.casefold() for p in reg['ordered_canonical_sites']};sites=[Path(p).resolve().as_posix() for p in value['actual_sys_path'] if Path(p).resolve().as_posix().casefold()in keys];siteok=sites==reg['ordered_canonical_sites'] and not any('site-packages'in p.lower() and Path(p).resolve().as_posix().casefold()not in keys for p in value['actual_sys_path'])
 nullok=independently_valid(value['null_sink_initial']) and all(r['original_literal']in ['nul','NUL','\\\\.\\NUL'] and r['canonical']=='\\\\.\\NUL' and independently_valid(r['evidence']) for r in value['allowed_null_opens'])
 gates=dict(metadata_exact=value['distribution_metadata']==expected,primary_exact=len(primary)==len(reg['primary_imports'])==len(value['primary_imports']) and all(primary),loaded_selected_exact=bool(selected) and all(selected),known_module_categories=not issues,module_ledger_complete=value['module_ledger_diagnostic']is None,site_order_exact=siteok,zero_denials=not value['denied_audit_attempts'],zero_process_observations=value['process_observations']==[] and value['process_observation_overflow_count']==0,source_cache_empty=value['source_cache_pyc_count']==0,isolated_no_site_no_bytecode=value['isolated_no_site_no_bytecode']is True,exact_null_evidence=nullok)
 return dict(valid=all(gates.values()),gates=gates,selected_module_rows=len(selected),fresh_unique_selected_paths=len(cache),no_target_imports_no_weightload=True,producer_module_enumeration_and_shared_OS_limits=True)
