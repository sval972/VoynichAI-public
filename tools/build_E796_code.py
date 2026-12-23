"""New versions only; old code, sources, reports and indices stay frozen."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E794_contract.py').read_text();s=s[s.index('def tree(v):'):s.index('\ndef analyze(')]
old="""                if type(x['nodetitle']) is not str:raise ValueError('node title')
                add(nodes,dict(index=len(nodes),source_JSON_pointer=pointer(path),nodetitle=x['nodetitle'],literal_casefold_phrase_counts={p:x['nodetitle'].casefold().count(p) for p in ['ars notaria','ars notoria']}))"""
new="""                label=x['nodetitle'];empty=type(label) is dict and len(label)==0
                if type(label) is not str and not empty:raise ValueError('node title')
                add(nodes,dict(index=len(nodes),source_JSON_pointer=pointer(path),label_JSON_pointer=pointer(path+['nodetitle']),nodetitle=label,nodetitle_type=type(label).__name__,empty_object_label=empty,literal_casefold_phrase_counts=None if empty else {p:label.casefold().count(p) for p in ['ars notaria','ars notoria']}))"""
assert s.count(old)==1;s=s.replace(old,new).replace("P2='TREE_PAGE_SCHEMA_ONLY'","P2='TREE_PAGE_SCHEMA_WITH_EMPTY_NODE_LABEL_ONLY'")
with (R/'tools/E796_contract.py').open('x',encoding='utf8') as f:f.write('import json,re\n'+s+'\n')
s=(R/'tools/E794_reference.py').read_text();s=s[s.index('def structure(value):'):s.index('\ndef inspect(')]
old="""                if not isinstance(x['nodetitle'],str):return fail
                row=dict(index=len(nodes),source_JSON_pointer=path(parts),nodetitle=x['nodetitle'],literal_casefold_phrase_counts=count(x['nodetitle']))"""
new="""                label=x['nodetitle'];empty=isinstance(label,dict) and len(label)==0
                if not isinstance(label,str) and not empty:return fail
                row=dict(index=len(nodes),source_JSON_pointer=path(parts),label_JSON_pointer=path(parts+('nodetitle',)),nodetitle=label,nodetitle_type=type(label).__name__,empty_object_label=empty,literal_casefold_phrase_counts=None if empty else count(label))"""
assert s.count(old)==1;s=s.replace(old,new).replace("P2='TREE_PAGE_SCHEMA_ONLY'","P2='TREE_PAGE_SCHEMA_WITH_EMPTY_NODE_LABEL_ONLY'")
with (R/'tools/E796_reference.py').open('x',encoding='utf8') as f:f.write('import json\nfrom tools.E792_reference import ptr_ok\n'+s+'\n')
s=(R/'tools/read_E794_index.py').read_text().replace('E794','E796').replace('TREE_PAGE_SCHEMA_ONLY','TREE_PAGE_SCHEMA_WITH_EMPTY_NODE_LABEL_ONLY').replace('PASS_SCOPED_STRUCTURE_RECORDS','PASS_SCOPED_LOCAL_EMPTY_NODE_INDEX')
s=s.replace("payload(a['analysis'] or {})","payload(read('results/E796/v1/run/00_analysis.json'))")
with (R/'tools/read_E796_index.py').open('x',encoding='utf8') as f:f.write(s)
with (R/'tools/view_E796_next.py').open('x',encoding='utf8') as f:f.write((R/'tools/view_E794_next.py').read_text().replace('E794','E796'))
print('E796 new tree implementations/readers constructed; old versions unchanged')
