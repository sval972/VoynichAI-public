"""Exact finite variable-length reading graph; literal strings, arbitrary precision, no language model."""
def checked_book(book):
 if not isinstance(book,dict) or not book:raise ValueError('nonempty dictionary')
 out={}
 for glyph,values in book.items():
  if not isinstance(glyph,str) or not glyph or not isinstance(values,(list,tuple,set,frozenset)) or not values:raise ValueError('nonempty literal key and label collection')
  if any(not isinstance(v,str) or not v for v in values):raise ValueError('nonempty plaintext labels')
  out[glyph]=tuple(sorted(set(values)))
 return dict(sorted(out.items()))
class ReadingGraph:
 def __init__(self,book):
  self.book=checked_book(book);self.trie={}
  for glyph,plains in self.book.items():
   node=self.trie
   for c in glyph:node=node.setdefault(c,{})
   node[None]=plains
 def parse(self,text):
  if not isinstance(text,str):raise ValueError('literal query string')
  n=len(text);edges=[[] for _ in range(n+1)]
  for i in range(n):
   node=self.trie
   for j in range(i,n):
    if text[j] not in node:break
    node=node[text[j]]
    for plain in node.get(None,()):edges[i].append(dict(start=i,end=j+1,plaintext=plain))
  states=[None]*(n+1);states[n]=dict(paths=1,minimum_components=0,maximum_components=0,minimum_plaintext_length=0,maximum_plaintext_length=0,lexical_minimum='',lexical_maximum='')
  for i in range(n-1,-1,-1):
   choices=[(e,states[e['end']]) for e in edges[i] if states[e['end']]['paths']]
   if not choices:states[i]=dict(paths=0,minimum_components=None,maximum_components=None,minimum_plaintext_length=None,maximum_plaintext_length=None,lexical_minimum=None,lexical_maximum=None);continue
   states[i]=dict(paths=sum(s['paths'] for e,s in choices),minimum_components=min(1+s['minimum_components'] for e,s in choices),maximum_components=max(1+s['maximum_components'] for e,s in choices),minimum_plaintext_length=min(len(e['plaintext'])+s['minimum_plaintext_length'] for e,s in choices),maximum_plaintext_length=max(len(e['plaintext'])+s['maximum_plaintext_length'] for e,s in choices),lexical_minimum=min(e['plaintext']+s['lexical_minimum'] for e,s in choices),lexical_maximum=max(e['plaintext']+s['lexical_maximum'] for e,s in choices))
  forward=[0]*(n+1);forward[0]=1
  for i in range(n):
   for e in edges[i]:forward[e['end']]+=forward[i]
  assert forward[n]==states[0]['paths'];serialized=[]
  for group in edges:
   for e in group:serialized.append({**e,'active':bool(forward[e['start']] and states[e['end']]['paths'])})
  first=states[0];return dict(ciphertext=text,**first,supported=first['paths']>0,readable_nonempty=bool(text) and first['paths']>0,unique_plaintext=first['paths']>0 and first['lexical_minimum']==first['lexical_maximum'],node_states=states,forward_path_counts=forward,edges=serialized)
