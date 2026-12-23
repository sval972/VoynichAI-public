from pathlib import Path
import sys,shutil
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1091_io as io
from tools.E1091_driver import run
manifest='data/metadata/E1091_owned_code_manifest_v1.json';assert io.verify(manifest);records=io.read('data/metadata/E1091_owned_inputs_v1.json')['records'];root=io.BASE+'/qualification/smoke_v1';io.owned(root).mkdir(exist_ok=False);results=[]
for i,name in enumerate(['E1090_control','E1090_nested_standard','E1090_nested_unsupported']):
    row=records[name];folder=root+'/'+str(i);io.owned(folder).mkdir();source=folder+'/owned.pdf';shutil.copyfile(io.owned(row['path']),io.owned(source));config=folder+'/config.json';io.write(config,dict(source=source,source_bytes=row['bytes'],source_SHA256=row['SHA256'],expected_page_count=2,owned_manifest=manifest));audit=run(config,folder+'/run',True);io.write(folder+'/audit.json',audit);assert audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['all_owned_children_ended']and audit['projection']['graph_profile_supported']is True and len(audit['projection']['font_records'])==1 and audit['projection']['all_declared_fonts_supported']is row['supported']and audit['primary']is(True if row['supported']else None);results.append(dict(fixture=name,P0=audit['P0'],primary=audit['primary'],complete_font_records=audit['projection']['font_records']))
io.write('data/metadata/E1091_owned_graph_smoke_v1.json',dict(utc=io.now(),status='PASS',records=results,not_full_qualification=True,source_document_APIs=0));io.storage();print('E1091 owned production-gate nested-font coverage smoke PASS; no source or images.')
