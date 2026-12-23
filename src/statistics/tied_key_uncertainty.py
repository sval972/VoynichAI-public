"""Finite tied-key pools and explicit abstention; no probabilistic confidence claim."""
UNK='<UNK>'

def outcomes(ciphertext,keys,primary,alphabet,lex):
 cs=[];freq=[]
 for key in keys:
  bag=''.join(sorted(alphabet[key[ord(c)-0xE000]] for c in ciphertext));candidates=lex.get(bag,[]);cs.append(candidates);freq.append(candidates[0] if candidates else UNK)
 assert primary in keys;reference=freq[keys.index(primary)];agreement=freq[0] if len(set(freq))==1 and freq[0]!=UNK else UNK
 singleton=cs[0][0] if cs and all(len(c)==1 for c in cs) and len({c[0] for c in cs})==1 else UNK
 return dict(candidates=cs,union_candidates=sorted({w for c in cs for w in c}),outputs=dict(primary=reference,consensus=agreement,singleton=singleton))

def summarize(rows,policy,vocabulary):
 emitted=[r for r in rows if r['outputs'][policy]!=UNK];wrong=[r for r in emitted if r['outputs'][policy]!=r['target']];errors=dict(target_outside_vocabulary=sum(r['target'] not in vocabulary for r in wrong),target_in_union=sum(r['target'] in r['union_candidates'] for r in wrong),target_in_vocabulary_not_union=sum(r['target'] in vocabulary and r['target'] not in r['union_candidates'] for r in wrong))
 assert sum(errors.values())==len(wrong)
 return dict(n=len(rows),emitted=len(emitted),correct=len(emitted)-len(wrong),wrong=len(wrong),abstained=len(rows)-len(emitted),errors=errors)
