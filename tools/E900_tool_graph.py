"""Bound exact project tooling imports with static candidates; no source-body access."""
import ast
from pathlib import Path
def discover(root,modules):
 root=Path(root);todo=list(modules);seen=set();paths=set()
 def candidate(name):
  if not(name=='tools'or name.startswith('tools.')):return
  p=root/('/'.join(name.split('.'))+'.py');q=root/('/'.join(name.split('.'))+'/__init__.py')
  if p.is_file()or q.is_file():todo.append(name)
 while todo:
  name=todo.pop()
  if name in seen:continue
  seen.add(name);p=root/('/'.join(name.split('.'))+'.py')
  if not p.is_file():p=root/('/'.join(name.split('.'))+'/__init__.py')
  if not p.is_file():continue
  paths.add(p.relative_to(root).as_posix());tree=ast.parse(p.read_bytes().decode('utf8'))
  for node in ast.walk(tree):
   if isinstance(node,ast.Import):
    for a in node.names:candidate(a.name)
   elif isinstance(node,ast.ImportFrom):
    module=node.module or''
    if node.level:module='.'.join(name.split('.')[:-node.level]+([module]if module else[]))
    candidate(module)
    for a in node.names:candidate(module+'.'+a.name)
 init=root/'tools/__init__.py'
 if init.is_file():paths.add('tools/__init__.py')
 return sorted(paths)
