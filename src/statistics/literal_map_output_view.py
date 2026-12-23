"""Explicit, reversible output view for supplied injective one-codepoint maps.

Source words/counts are untouched. This adapter does not infer a hidden key.
"""
from types import MappingProxyType

class LiteralMapOutputView:
 def __init__(self,alphabet,literal_map):
  A=tuple(sorted(alphabet))
  if not A or len(A)!=len(set(A)) or any(not isinstance(c,str) or len(c)!=1 for c in A):raise ValueError('distinct one-codepoint source alphabet required')
  supplied=dict(literal_map)
  if set(supplied)!=set(A) or any(not isinstance(c,str) or len(c)!=1 for c in supplied.values()) or len(set(supplied.values()))!=len(A):raise ValueError('complete injective one-codepoint literal map required')
  G=set(supplied.values());U=set(A)|G;permutation={supplied[c]:c for c in A}
  for raw,canonical in zip(sorted(U-G),sorted(U-set(A))):permutation[raw]=canonical
  assert set(permutation)==U and set(permutation.values())==U and len(set(permutation.values()))==len(U)
  self.alphabet=A;self.literal_map=MappingProxyType(supplied);self.raw_to_canonical=MappingProxyType(permutation);self.canonical_to_raw=MappingProxyType({v:k for k,v in permutation.items()})
 def canonicalize(self,text):return ''.join(self.raw_to_canonical.get(c,c) for c in text)
 def restore(self,text):return ''.join(self.canonical_to_raw.get(c,c) for c in text)
 def canonical_channel(self,raw_units,raw_rules):return tuple(self.canonicalize(u) for u in raw_units),tuple((s,self.canonicalize(u)) for s,u in raw_rules)
 def provenance(self):return dict(source_alphabet=list(self.alphabet),literal_map=dict(self.literal_map),raw_to_canonical=dict(self.raw_to_canonical),canonical_to_raw=dict(self.canonical_to_raw),source_words_and_rule_input_spellings_unchanged=True,view_explicit_not_raw_corpus_replacement=True)
