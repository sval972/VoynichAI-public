"""Frozen-key metrics: type/occurrence hits, exact words and known-script constraints."""
from src.statistics.separate_passage import decode,summarize,key_accuracy

def metrics(rows,key,alphabet,truth,lex,hebrew=False):
 pred=decode(rows,key,alphabet,lex);bags={}
 for r,p in zip(rows,pred):
  bag=''.join(sorted(r['ciphertext']))
  if bag in bags:assert bags[bag]==p['bag_hit']
  bags[bag]=p['bag_hit']
 counts=summarize(pred);counts.update(type_hits=sum(bags.values()),bag_types=len(bags))
 finals=set('ךםןףץ')
 violations=sum(sum(alphabet[key[ord(c)-0xE000]] in finals for c in r['ciphertext'])>1 for r in rows) if hebrew else None
 return dict(counts=counts,key_accuracy=key_accuracy(rows,key,truth),final_count_violations=violations),pred
