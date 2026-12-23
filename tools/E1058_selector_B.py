import json
from pathlib import Path
from itertools import product

def decode(path):
 def unique(pairs):
  out={}
  for key,value in pairs:
   if key in out:raise ValueError('duplicate')
   out[key]=value
  return out
 def fail(value):raise ValueError('nonfinite')
 raw=Path(path).read_bytes().decode('utf8',errors='strict');decoder=json.JSONDecoder(object_pairs_hook=unique,parse_constant=fail);start=len(raw)-len(raw.lstrip(' \r\n\t'));value,end=decoder.raw_decode(raw,start)
 if raw[end:].strip(' \r\n\t'):raise ValueError('trailing bytes')
 stack=[value]
 while stack:
  item=stack.pop()
  if isinstance(item,str)and any(0xD800<=ord(c)<=0xDFFF for c in item):raise ValueError('non scalar')
  if isinstance(item,dict):stack.extend(item.keys());stack.extend(item.values())
  if isinstance(item,list):stack.extend(item)
 return value

def select(path,split_path,levels):
 from tools.E896_common import local
 source=decode(local(path));split=decode(local(split_path));allowed={'H','L','I','groups','fold_groups','folio_groups','loci','pages','characters','tokens'}
 if not isinstance(source,dict)or sorted(source)!=['cells','comparisons','coverage','support']:raise ValueError('root')
 cells=source['cells'];combos=list(product(levels['H'],levels['L'],levels['I']))
 if type(cells)is not list or len(cells)!=len(combos):raise ValueError('cells')
 def gs(items):
  if type(items)is not list:raise ValueError('list')
  prior=None
  for x in items:
   if type(x)is not str or len(x)<1 or len(x)>32 or(prior is not None and x<=prior):raise ValueError('ordered names')
   if x not in split or type(split[x])is not dict or split[x].get('split')!='train':raise ValueError('excluded group')
   prior=x
  return items[:]
 rows=[];seen={};all_names=[]
 for i in range(len(combos)):
  cell=cells[i]
  if type(cell)is not dict or set(cell)!=allowed:raise ValueError('cell fields')
  actual=[cell['H'],cell['L'],cell['I']]
  if actual!=list(combos[i])or any(type(x)is not str for x in actual):raise ValueError('order or state')
  names=gs(cell['groups'])
  if type(cell['folio_groups'])is not int or cell['folio_groups']!=len(names):raise ValueError('count')
  foldmap=cell['fold_groups']
  if type(foldmap)is not dict or sorted(foldmap)!=['0','1','2','3','4']:raise ValueError('folds')
  copy={};members={}
  for fold in ['0','1','2','3','4']:
   copy[fold]=gs(foldmap[fold])
   for name in copy[fold]:
    if name in members or(name in seen and seen[name]!=fold):raise ValueError('overlap/conflict')
    members[name]=fold;seen[name]=fold
  if sorted(members)!=names:raise ValueError('fold coverage')
  all_names+=names;rows.append({'profile':actual,'groups':names,'fold_groups':copy})
 if type(source['support'])is not dict or gs(source['support']['groups'])!=sorted(set(all_names)):raise ValueError('support')
 return rows
