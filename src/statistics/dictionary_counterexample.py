"""Exact post-result certificates for hard dictionary-hit objectives."""
from collections import Counter,defaultdict

def plain_permutation(truth,key):
 assert sorted(truth)==sorted(key)==list(range(len(truth)))
 p=[0]*len(truth)
 for cipher,plain in enumerate(truth):p[plain]=key[cipher]
 return p

def cycles(p):
 assert sorted(p)==list(range(len(p)));seen=set();out=[]
 for i in range(len(p)):
  if i in seen:continue
  cycle=[];j=i
  while j not in seen:seen.add(j);cycle.append(j);j=p[j]
  if len(cycle)>1:out.append(cycle)
 return out

def canonical_path(truth,key):
 current=list(truth);out=[dict(key=current[:],swap=None)]
 for i in range(len(key)):
  if current[i]==key[i]:continue
  j=current.index(key[i]);current[i],current[j]=current[j],current[i];out.append(dict(key=current[:],swap=[i,j]))
 assert current==list(key)
 return out

def dictionary(fit_words):
 d=defaultdict(list)
 for r in fit_words:d[''.join(sorted(r['word']))].append(r)
 return {b:[r['word'] for r in sorted(rr,key=lambda r:(-r['count'],r['word']))] for b,rr in d.items()}

def decompose(rows,truth,key,alphabet,lex):
 p=plain_permutation(truth,key);table={c:alphabet[p[i]] for i,c in enumerate(alphabet)};counts=Counter();types=defaultdict(Counter);examples=[];correct=reference=0
 for r in rows:
  target=r['target'];old=''.join(sorted(target));new=''.join(sorted(table[c] for c in target));oldcs=lex.get(old,[]);newcs=lex.get(new,[]);same=old==new
  category=('gain' if newcs else 'neither_'+('unchanged' if same else 'changed')) if not oldcs else ('both_'+('unchanged' if same else 'changed') if newcs else 'loss')
  counts[category]+=1;types[category][target]+=1;pred=newcs[0] if newcs else '<UNK>';base=oldcs[0] if oldcs else '<UNK>';correct+=pred==target;reference+=base==target
  assert same or pred!=target
  if category in ('gain','loss','both_changed'):examples.append(dict(token_id=r['token_id'],target=target,category=category,old_bag=old,new_bag=new,prediction=pred,reference_prediction=base))
 oldhits=sum(counts[c] for c in ['both_changed','both_unchanged','loss']);newhits=sum(counts[c] for c in ['both_changed','both_unchanged','gain'])
 return dict(n=len(rows),counts=dict(sorted(counts.items())),true_hits=oldhits,selected_hits=newhits,hit_delta=newhits-oldhits,gains=counts['gain'],losses=counts['loss'],correct=correct,true_key_correct=reference,type_counts={c:[dict(word=w,count=n) for w,n in sorted(t.items(),key=lambda x:(-x[1],x[0]))] for c,t in sorted(types.items())}),examples

def weighted_bags(rows):return Counter(''.join(sorted(r['target'])) for r in rows)
def permutation_hits(bags,p,alphabet,lex):
 table=str.maketrans({c:alphabet[p[i]] for i,c in enumerate(alphabet)})
 return sum(n for bag,n in bags.items() if ''.join(sorted(bag.translate(table))) in lex)
