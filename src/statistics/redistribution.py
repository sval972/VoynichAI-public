"""Character redistribution and dictionary-only diagnostics; nulls have no target."""
import random
from collections import Counter

def redistribute(rows,seed):
 chars=[c for r in rows for c in r['ciphertext']];order=list(range(len(chars)));random.Random(seed).shuffle(order);flat=''.join(chars[i] for i in order);out=[];offset=0
 for r in rows:
  n=len(r['ciphertext']);out.append(dict(token_id=r['token_id'],book=r['book'],block=r['block'],ciphertext=flat[offset:offset+n]));offset+=n
 assert offset==len(flat)
 return out,order

def metrics(rows,key,alphabet,lex):
 pp=[];types={}
 for r in rows:
  bag=''.join(sorted(alphabet[key[ord(ch)-0xE000]] for ch in r['ciphertext']));cs=lex.get(bag,[]);word=cs[0] if cs else '<UNK>';b=''.join(sorted(r['ciphertext']));types[b]=bool(cs);pp.append(dict(token_id=r['token_id'],book=r['book'],block=r['block'],candidate_count=len(cs),prediction=word,hit=bool(cs),natural_correct=word==r['target'] if 'target' in r else None))
 natural=all('target' in r for r in rows);assert natural or all('target' not in r for r in rows)
 return dict(tokens=len(rows),bag_types=len(types),occurrence_hits=sum(p['hit'] for p in pp),type_hits=sum(types.values()),unique_hits=sum(p['candidate_count']==1 for p in pp),ambiguous_hits=sum(p['candidate_count']>1 for p in pp),natural_correct=sum(p['natural_correct'] for p in pp) if natural else None),pp
