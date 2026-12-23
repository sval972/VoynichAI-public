from pathlib import PurePosixPath
import ast
def safe_member(name):
    p=PurePosixPath(name)
    if not name or p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name:raise ValueError('Unsafe ZIP member')
    return name
def bounded_inventory(infos,selected):
    if len(infos)>2000:raise ValueError('Member cap')
    names=[safe_member(z.filename) for z in infos]
    if len(set(names))!=len(names):raise ValueError('Duplicate members')
    total=0
    for z in infos:
        if z.filename in selected:
            if z.file_size>2*1024*1024:raise ValueError('Selected member cap')
            total+=z.file_size
    if total>8*1024*1024:raise ValueError('Selected total cap')
    return names
def import_inventory(source):
    tree=ast.parse(source);out=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):out.append(dict(line=node.lineno,kind='import',names=[z.name for z in node.names]))
        elif isinstance(node,ast.ImportFrom):out.append(dict(line=node.lineno,kind='from',module=node.module,level=node.level,names=[z.name for z in node.names]))
    return sorted(out,key=lambda z:z['line'])
