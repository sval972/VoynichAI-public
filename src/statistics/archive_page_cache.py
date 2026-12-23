"""Admit only the sealed TRAIN prediction archive; do not parse global corpus."""
import csv,gzip,json,math,re
from collections import defaultdict
from src.statistics.prequential_cache import PrequentialLengthCache
MODELS=('M1P','M2P','M1P_LEX','M2P_LEX')
FIELDS=('model','fold','folio_group','locus_id','token_index','token','length','nll_bits','novel_to_fit','probability_components')
def admit_rows(rows,folds,split):
 pending=[];out=[];seen=set();last_locus=None;closed=set();base={};page_contract={}
 for raw in rows:
  if set(raw)!=set(FIELDS) or raw['model']!=MODELS[len(pending)]:raise ValueError('Complete original four-model row order required')
  group=raw['folio_group'];fold=int(raw['fold']);locus=raw['locus_id'];page=locus.split('.',1)[0];token=raw['token'];i=int(raw['token_index']);L=int(raw['length']);novel=int(raw['novel_to_fit'])
  assignment=split.get(group);role=assignment.get('split') if isinstance(assignment,dict) else assignment
  if role!='train' or folds.get(group)!=fold:raise ValueError('Main TRAIN and frozen development fold required')
  if not re.fullmatch(r'f[0-9]+[rv][0-9]*',page) or '.' not in locus or not locus.split('.',1)[1] or not token or L!=len(token) or not set(token)<=set('abcdefghijklmnopqrstuvxyz') or i<0 or novel not in (0,1):raise ValueError('Original bounded EVA token/locus required')
  if isinstance(assignment,dict) and page not in assignment['pages']:raise ValueError('Page must belong to the original physical-folio assignment')
  loss=float(raw['nll_bits']);detail=json.loads(raw['probability_components'])
  if not math.isfinite(loss) or not 0<=loss<=10000 or detail['character_model']!=raw['model'].removesuffix('_LEX') or type(detail['missing_fitting_length']) is not bool:raise ValueError('Fixed finite original probabilities required')
  common=(fold,group,locus,i,token,L,novel,detail['missing_fitting_length'])
  if pending and pending[0][0]!=common:raise ValueError('Model records must retain identical target metadata')
  pending.append((common,loss,detail))
  if len(pending)<4:continue
  _,bits,component=pending[1];lex=pending[3][1];key=(locus,i)
  if key in seen:raise ValueError('Duplicate token key')
  seen.add(key)
  if locus!=last_locus:
   if last_locus is not None:closed.add(last_locus)
   if locus in closed or i!=0:raise ValueError('Contiguous archived loci starting at index zero required')
  elif i!=out[-1]['token_index']+1:raise ValueError('Contiguous token indices required')
  last_locus=locus;contract=(fold,group)
  if page in page_contract and page_contract[page]!=contract:raise ValueError('Page cannot cross development fold or physical group')
  page_contract[page]=contract;bk=(fold,token)
  if bk in base and base[bk]!=bits:raise ValueError('Base word probability must be fixed within view/fold')
  base[bk]=bits
  if component['character_nll_bits']!=bits or component['lexical_weight']!=0:raise ValueError('Unmodified character-only M2P base required')
  out.append(dict(fold=fold,folio_group=group,locus_id=locus,page=page,token_index=i,token=token,length=L,base_nll_bits=bits,lex_nll_bits=lex,novel_to_fit=bool(novel),missing_fitting_length=component['missing_fitting_length']));pending=[]
 if pending or not out:raise ValueError('Nonempty complete archived model blocks required')
 return out

def read_archive(path,folds,split):
 with gzip.open(path,'rt',encoding='utf-8',newline='') as file:return admit_rows(csv.DictReader(file),folds,split)

def score_pages(rows):
 bypage=defaultdict(list)
 for r in rows:bypage[r['page']].append(r)
 scored=[];states=[]
 for page,items in bypage.items():
  cache=PrequentialLengthCache(20);mid=len(items)//2;other=PrequentialLengthCache.from_snapshot(cache.snapshot()) if mid==0 else None;middle=cache.snapshot() if mid==0 else None;resume=0
  for i,r in enumerate(items):
   z=cache.predict_and_observe(r['token'],r['base_nll_bits']);scored.append({**r,**z,'cache_nll_bits':z['nll_bits'],'seen_earlier_on_page':z['prior_count']>0})
   if other is not None:
    if other.predict_and_observe(r['token'],r['base_nll_bits'])!=z:raise AssertionError('Serialization must replay exact scores')
    resume+=1
   if i+1==mid:middle=cache.snapshot();other=PrequentialLengthCache.from_snapshot(json.loads(json.dumps(middle)))
  assert other is not None and other.snapshot()==cache.snapshot();states.append(dict(page=page,fold=items[0]['fold'],folio_group=items[0]['folio_group'],tokens=len(items),midpoint=mid,midpoint_state=middle,final_state=cache.snapshot(),resumed_predictions=resume))
 return scored,states

