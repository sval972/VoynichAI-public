"""E097 ciphertext-only requests and prespecified selected-key arms."""
import random
from collections import defaultdict
from src.statistics.length_order import conditioned_order
VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']
ARMS=['U','O','ORACLE','ROTATE_U'];FAMILIES=['ALL','LENGTH']
def validate_key(key,n):
 if not n or len(key)!=n or any(type(x)!=int for x in key) or sorted(key)!=list(range(n)):raise ValueError('Not a bijection')
 return key
def rotate(key):
 validate_key(key,len(key));return [(x+1)%len(key) for x in key]
def selected(outputs):
 if not outputs:raise ValueError('No outputs')
 return min(outputs,key=lambda r:(-r['final_score'],r['start']))
def candidates(ciphertext,alphabet,key,lexicon):
 validate_key(key,len(alphabet));indices=[ord(ch)-0xE000 for ch in ciphertext]
 if not indices or any(i<0 or i>=len(key) for i in indices):raise ValueError('Invalid cipher token')
 bag=''.join(sorted(alphabet[key[i]] for i in indices));return sorted(lexicon.get(bag,[])) or ['<UNK>']
def orders(requests,view,family,repetition):
 if family not in FAMILIES or repetition not in range(100):raise ValueError('Invalid reference')
 rng=random.Random(970000+10000*VIEWS.index(view)+1000*FAMILIES.index(family)+repetition);out=[]
 for r in requests:
  p=list(range(len(r['lengths'])))
  if repetition:
   if family=='ALL':rng.shuffle(p)
   else:p=conditioned_order(r['lengths'],rng)
  out.append(p)
 return out
