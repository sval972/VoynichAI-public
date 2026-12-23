from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/E1031_driver.py';h=sha(old);s=(R/old).read_text().replace('E1031','E1032').replace('else 20)','else 30)')
a=s.index("    blocks=payload['blocks']");b=s.index('    assert summarize',a)
s=s[:a]+'''    metadata=payload['metadata'];selection=payload['selection']
    if metadata is not None:
     assert metadata['directory_member_count']==len(metadata['members'])<=4096 and [r['index']for r in metadata['members']]==list(range(len(metadata['members']))) and metadata['member_payload_decompressions']==0 and metadata['reported_member_CRCs_not_verified'] is True
     assert selection is not None and selection['primary']==all(selection['conditions'].values()) and selection['file_records']+selection['directory_records']==len(metadata['members'])
    else:assert selection is None
'''+s[b:]
s=s.replace("{'blocks','selection','projection'}","{'metadata','selection','projection'}").replace("summarize(load(c['source']),blocks,s)","summarize(load(c['source']),metadata,selection)").replace('UNIQUE_STATIC_BUNDLE_LITERAL_ONLY','EXPECTED_OPAQUE_BUNDLE_DIRECTORY_ONLY').replace('NO_UNIQUE_STATIC_BUNDLE_LITERAL','EXPECTED_BUNDLE_DIRECTORY_NONPASS').replace('NOT_READY_COMPLETE_STATIC_LOCATOR','NOT_READY_COMPLETE_OPAQUE_DIRECTORY').replace('no_linked_resource_data_or_native_admission','no_member_payload_or_native_admission').replace('complete static-page metadata audit ended; no raw source or unselected links displayed.','complete opaque bundle directory audit ended; no member body or full directory rows displayed.')
ast.parse(s);new='tools/E1032_driver.py';(R/new).open('x',encoding='utf8',newline='\n').write(s);assert sha(old)==h
oldq='tools/qualify_E1007_directory_OP_v2.py';hq=sha(oldq);s=(R/oldq).read_text().replace('from tools import E1007_io as io','from tools import E1032_io as io').replace('from tools.E1007_owned_packets import archive','from tools.E1032_owned import archive').replace('directory_v2','directory_v1').replace("'tools/E1007_owned_packets.py'","'tools/E1032_owned.py'").replace("'tools/qualify_E1007_directory_OP_v2.py'","'tools/qualify_E1032_directory_v1.py'").replace("print('E1007","print('E1032")
ast.parse(s);newq='tools/qualify_E1032_directory_v1.py';(R/newq).open('x',encoding='utf8',newline='\n').write(s);assert sha(oldq)==hq
write('data/metadata/E1032_directory_framework_preparation.json',dict(utc=now(),prior_sources_unchanged={old:h,oldq:hq},new_bindings={p:sha(p)for p in [new,newq]},directory_readers_reused_exact_E1007=True,all_actual_member_bodies_DEFAULT_CLOSED=True,no_actual_bundle_request=True));print('E1032 complete-directory driver and fresh scoped inherited directory qualifier prepared; no actual bundle request.')
