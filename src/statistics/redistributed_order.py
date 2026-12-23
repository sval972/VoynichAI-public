"""E098 structural join and reference orders without synthetic plaintext targets."""
from collections import Counter,defaultdict
import random
from src.statistics.length_order import conditioned_order
VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];ARMS=['NATURAL','NULL0','NULL1'];FAMILIES=['ALL','LENGTH']
def join_slots(natural,synthetic=None):
 rr=natural if synthetic is None else synthetic
 if len(natural)!=len(rr):raise ValueError('Slot count mismatch')
 if synthetic is not None and any(set(r)!={'token_id','book','block','ciphertext'} for r in rr):raise ValueError('Synthetic fields not allowed')
 clean=[]
 for a,b in zip(natural,rr):
  if any(a[k]!=b[k] for k in ['token_id','book','block']) or len(a['ciphertext'])!=len(b['ciphertext']):raise ValueError('Slot mismatch')
  clean.append({k:b[k] for k in ['token_id','book','block','ciphertext']})
 if Counter(''.join(r['ciphertext'] for r in clean))!=Counter(''.join(r['ciphertext'] for r in natural)):raise ValueError('Character totals changed')
 return clean
def chunks(rows):
 out=[]
 for r in rows:
  parts=r['token_id'].split('|')
  if len(parts)!=4 or not parts[3].isdigit():raise ValueError('Invalid token ID')
  k=(r['book'],r['block'],'|'.join(parts[:3]))
  if not out or out[-1][0]!=k:out.append((k,[]))
  out[-1][1].append(r)
 return out
def orders(req,view,family,rep):
 if family not in FAMILIES or rep not in range(100):raise ValueError('Invalid reference')
 rng=random.Random(980000+10000*VIEWS.index(view)+1000*FAMILIES.index(family)+rep);out=[]
 for r in req:
  p=list(range(len(r['lengths'])))
  if rep:
   if family=='ALL':rng.shuffle(p)
   else:p=conditioned_order(r['lengths'],rng)
  out.append(p)
 return out
