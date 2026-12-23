import itertools
from tools.E844_io import read
TOP={'cells','comparisons','coverage','support'}
CELL={'H','L','I','groups','fold_groups','folio_groups','loci','pages','characters','tokens'}

def select(path,split_path,levels):
 v=read(path);split=read(split_path)
 if type(v)is not dict or set(v)!=TOP or type(v['cells'])is not list or len(v['cells'])!=120:raise ValueError('schema')
 expected=list(itertools.product(*(levels[f]for f in ['H','L','I'])));rows=[];union=set();folds={}
 def groups(value):
  if type(value)is not list or any(type(x)is not str or not 1<=len(x)<=32 for x in value)or value!=sorted(set(value)):raise ValueError('groups')
  if any(x not in split or split[x].get('split')!='train'for x in value):raise ValueError('TRAIN only')
  return value
 for c,profile in zip(v['cells'],expected):
  if type(c)is not dict or set(c)!=CELL or tuple(c[f]for f in ['H','L','I'])!=profile:raise ValueError('profile')
  gs=groups(c['groups']);fg=c['fold_groups']
  if type(c['folio_groups'])is not int or c['folio_groups']!=len(gs)or type(fg)is not dict or set(fg)!=set('01234'):raise ValueError('partition')
  flat=[]
  for fold in '01234':
   vals=groups(fg[fold]);flat+=vals
   for g in vals:
    if g in folds and folds[g]!=fold:raise ValueError('fold conflict')
    folds[g]=fold
  if sorted(flat)!=gs or len(set(flat))!=len(flat):raise ValueError('partition')
  union.update(gs);rows.append(dict(profile=list(profile),groups=gs,fold_groups={f:fg[f]for f in '01234'}))
 if type(v['support'])is not dict or groups(v['support']['groups'])!=sorted(union):raise ValueError('support union')
 return rows
