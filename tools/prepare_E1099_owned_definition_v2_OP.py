from pathlib import Path
import sys,ast,importlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1099_io as io
from tools.E1096_runtime import records,Trace,normalized,forbidden
io.original();reg=io.read('data/metadata/E1099_runtime_supplement_preregistration_v2.json');assert io.verify_map(reg['bindings']) and all(not(R/p).exists() for p in reg['original_source_missing_paths']);old=io.read('data/metadata/E1099_stage_profile.json')['profile'];prior_manifest=io.read('data/metadata/E1099_owned_manifest.json');records(old['runtime_records']);root=io.BASE+'/qualification/binary_window_v2';io.local(root).mkdir(parents=True,exist_ok=False);io.local(root+'/.gitattributes').open('x',encoding='ascii').write('common_ascii.txt -text -diff -whitespace\n');p=root+'/common_ascii.txt';io.local(p).open('xb').write(b'E1099 V2 OWNED BINARY WRAPPER\nASCII exact line\r\n\nEND OWNED E1099\n');io.write(root+'/intent.json',dict(utc=io.now(),path=p,bytes=io.local(p).stat().st_size,SHA256=io.sha(p),once=True,owned=True))
paths=set(prior_manifest['bindings'])|set(reg['bindings'])|{'data/metadata/E1099_runtime_supplement_preregistration_v2.json','data/metadata/E1099_runtime_code_editions_v2.json','tools/prepare_E1099_owned_definition_v2_OP.py','tools/prepare_E1099_runtime_editions_v2_OP.py','reports/E1097_E1098_RUNTIME_SELECTION_LIMIT_ADDENDUM.md','data/metadata/E1097_E1098_runtime_coverage_addendum_seal.json'}
for folder,pat in [('tools','*E1099*'),('data/metadata','E1099*'),('experiments','E1099*'),(root,'*')]:paths.update(p.relative_to(R).as_posix() for p in (R/folder).rglob(pat) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
names=set();declarations=[]
for p in sorted(paths):
    if not p.endswith('.py'):continue
    tree=ast.parse(io.local(p).read_text())
    for node in ast.walk(tree):
        imported=[a.name for a in node.names] if isinstance(node,ast.Import) else [node.module] if isinstance(node,ast.ImportFrom) and node.module else []
        for name in imported:
            top=name.split('.')[0]
            if top in ['tools','src']:continue
            assert top not in ['fitz','pypdf','pymupdf'] and top in sys.stdlib_module_names,(p,name,'undeclared nonstdlib import')
            names.add(name);declarations.append(dict(project_file=p,module=name))
mapping={r['path']:r['sha256'] for r in old['runtime_records']};trace=Trace();origins=[]
for name in sorted(names):
    module=importlib.import_module(name);spec=module.__spec__;file=getattr(module,'__file__',None);origin=getattr(spec,'origin',None)
    row=dict(module=name,spec_origin=origin,file=None,interpretation='BUILTIN_OR_FROZEN_SELECTED_INTERPRETER_DLL' if origin in ['built-in','frozen'] else 'DECLARED_MODULE_FILE')
    if file is not None:
        path=normalized(file);assert not forbidden(path);h=trace.digest(path,'EXPLICIT_STDLIB_DEFINITION')
        if path in mapping:assert mapping[path]==h,'Do not silently update inherited runtime'
        else:mapping[path]=h
        row.update(file=path,SHA256=h)
    else:assert origin in ['built-in','frozen']
    origins.append(row)
runtime=[dict(path=p,sha256=h) for p,h in sorted(mapping.items())];records(runtime);assert all(mapping[r['path']]==r['sha256'] for r in old['runtime_records'])
module_map='data/metadata/E1099_explicit_stdlib_origins_v2.json';io.write(module_map,dict(utc=io.now(),scope='DIRECT_DECLARATIONS_OF_SELECTED_PROJECT_FILES_NOT_ALL_TRANSITIVE_IMPORTS_OR_OS',declarations=declarations,module_origins=origins,definition_digest_trace=trace.events,unchanged_inherited_selected_records=len(old['runtime_records']),new_total_selected_records=len(runtime),interpreter_record=next(r for r in runtime if r['path']==old['interpreter']),selected_Python_DLL_records=[r for r in runtime if r['path'].lower().endswith('/python313.dll')],source_calls=0,no_PDF_package_import=True));paths.add(module_map)
bindings=[dict(path=io.local(p).as_posix(),sha256=io.sha(p)) for p in sorted(paths,key=lambda p:io.local(p).as_posix())];records(bindings);profile=dict(schema=1,roles=old['roles'],interpreter=old['interpreter'],inherited_records=old['inherited_records'],runtime_records=runtime,binding_records=bindings)
io.write(io.PROFILE,dict(utc=io.now(),profile=profile,all35_prior_records_unchanged=True,explicit_stdlib_origin_map=module_map,explicit_stdlib_origin_map_SHA256=io.sha(module_map),selected_direct_declarations_not_transitive_or_OS_attestation=True));paths.add(io.PROFILE);io.write(io.OWNED,dict(utc=io.now(),bindings={p:io.sha(p) for p in sorted(paths)},source_calls=0,v1_snapshots_retained=True,before_v2_tests=True));io.storage();print('E1099 v2 full prior35 plus explicit declared stdlib records defined:',len(runtime),'runtimefiles;',len(origins),'module origins. No source/PDF/deniedpath access.')
