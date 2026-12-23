"""LR007 static source inventory and independent byte/tree/source anchor audit."""
from pathlib import Path
import sys,ast,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/LR007/v2');assert O.exists() and not (O/'validation_v2.json').exists() and not (O/'static_inventory_v2.json').exists();manifest=load('data/metadata/LR007_HTTP_manifest_v2.json');inv=load('data/metadata/LR007_source_inventory_v2.json');assert len(manifest['responses'])==12 and manifest['total_bytes']<=10485760;assert not manifest['repository_code_executed'] and not manifest['corpus_or_native_data_acquired'];cur=load('data/raw/LR007_naibbe/03_tree.json');hist=load('data/raw/LR007_naibbe/v2_sources/11_historical_tree.json');tree={z['path']:z for z in cur['tree']};old={z['path']:z for z in hist['tree']};assert not cur['truncated'] and not hist['truncated'] and len(cur['tree'])==544 and len(hist['tree'])==540;roles=[];static=[]
for z in manifest['responses']:
 assert z['status']==200 and sha(z['path'])==z['sha256'] and Path(z['path']).stat().st_size==z['bytes']<=1048576;assert z['url'].startswith(('https://api.github.com/repos/greshko/naibbe-cipher','https://raw.githubusercontent.com/greshko/naibbe-cipher/'));roles.append(dict(path=z['path'],sha256=z['sha256'],role='static_metadata_or_whitelisted_code_no_corpus'))
allowed={'README.md','LICENSE','naibbe.py','naibbe_v2.py','naibbe_cv_vc_reuse.py','decrypt_naibbe.py','references/naibbe_tables.csv'};assert {z['repository_path'] for z in inv['sources']}==allowed
for z in inv['sources']:
 raw=Path(z['local_path']).read_bytes();blob=hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest();assert blob==z['Git_blob_SHA1']==tree[z['repository_path']]['sha']==old[z['repository_path']]['sha'];assert sha(z['local_path'])==z['sha256']
 if not z['repository_path'].endswith('.py'):continue
 text=raw.decode('utf8');module=ast.parse(text);literal={};imports=[];functions=[];io=[]
 for node in module.body:
  if isinstance(node,(ast.Import,ast.ImportFrom)):imports.append(ast.get_source_segment(text,node))
  if isinstance(node,ast.FunctionDef):functions.append(dict(name=node.name,line=node.lineno,end=node.end_lineno))
  if isinstance(node,ast.Assign):
   try:value=ast.literal_eval(node.value)
   except (ValueError,TypeError):continue
   for target in node.targets:
    if isinstance(target,ast.Name):literal[target.id]=value
 for node in ast.walk(module):
  if isinstance(node,ast.Call) and (isinstance(node.func,ast.Name) and node.func.id=='open' or isinstance(node.func,ast.Attribute) and node.func.attr in ('read_csv','read_excel')):io.append(dict(line=node.lineno,expression=ast.get_source_segment(text,node)))
 static.append(dict(repository_path=z['repository_path'],local_path=z['local_path'],source_sha256=z['sha256'],imports=imports,literal_globals=literal,function_inventory=functions,IO_call_inventory=io,source_executed=False))
checks=[('naibbe.py','RESPACING = 17'),('naibbe.py','SPACE_REMOVAL_RATE = 0.03'),('naibbe.py','if combined not in unigram_glyphs:'),('naibbe.py','while True:'),('naibbe_v2.py','MAX_BIGRAM_RETRIES = 10000'),('naibbe_v2.py','pair != (code_prefix, code_suffix)'),('naibbe_v2.py','if not accepted:'),('naibbe_cv_vc_reuse.py','ENABLE_SHORT_RANGE_REUSE = True'),('naibbe_cv_vc_reuse.py','ENABLE_LONG_RANGE_REUSE = True'),('decrypt_naibbe.py','unigram_map[glyph] = letter'),('decrypt_naibbe.py','BASIC = True'),('decrypt_naibbe.py','MARK_COMPOUND = True')];anchors=[]
for name,anchor in checks:
 z=next(z for z in inv['sources'] if z['repository_path']==name);lines=Path(z['local_path']).read_text(encoding='utf8').splitlines();ids=[i+1 for i,line in enumerate(lines) if anchor in line];expected=2 if name=='naibbe_cv_vc_reuse.py' and anchor.startswith('ENABLE_') else 1;assert len(ids)==expected;anchors.append(dict(repository_path=name,source_sha256=z['sha256'],anchor=anchor,matching_lines=ids,first_declaration_line=ids[0],self_test_duplicate_retained=len(ids)>1))
for name in ('naibbe.py','naibbe_v2.py','naibbe_cv_vc_reuse.py'):
 z=next(z for z in inv['sources'] if z['repository_path']==name);text=Path(z['local_path']).read_text(encoding='utf8');assert 'normalize("NFD", text)' in text and '.isalpha()' in text and '.replace("W", "UU").replace("J", "I").replace("K", "C")' in text;assert 'Any publications making use' in text and 'shall cite' in text
license_z=next(z for z in inv['sources'] if z['repository_path']=='LICENSE');assert 'MIT License' in Path(license_z['local_path']).read_text(encoding='utf8');prior=prior_checks();dump(O/'static_inventory_v2.json',dict(source_inventory=inv,roles=roles,python_sources=static,source_anchors=anchors,licensed_citation_header_present=True,standalone_LICENSE_is_standard_MIT=True,licence_scope_not_legal_interpretation=True,source_code_not_imported_or_executed=True,table_catalog_not_enumerated=True));dump(O/'validation_v2.json',dict(status='pass',verifier_sha256=sha(__file__),HTTP_byte_hashes_verified=12,whitelisted_Git_blob_identities=7,historical_matching_source_blobs=7,current_metadata_entries=544,historical_metadata_entries=540,Python_AST_sources=4,literal_source_anchors=12,prior_unique_hash_checks=len(prior),original500entry_gate_failure_preserved=True,original_singleton_anchor_failure_preserved=True,no_table_collision_experiment_or_native_statistics=True,new_corpus_or_native_content_acquired=False));print(load(O/'validation_v2.json'))
