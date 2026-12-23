"""Exact immutable row/value sharing; qualify before scientific use."""
from collections import Counter,defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction as F
from types import MappingProxyType
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource

ORIGINAL_NEXT_PROBABILITY=UnicodeEOSWordSource.next_probability

@dataclass(frozen=True,slots=True)
class FrozenTransitionRows(Mapping):
 context_rows: object
 token_columns: object
 rows: tuple
 preparation_path: str
 unique_fraction_values: int
 def __getitem__(self,key):
  context,token=key
  return self.rows[self.context_rows[context]][self.token_columns[token]]
 def __iter__(self):
  for ctx in self.context_rows:
   for c in self.token_columns:yield ctx,c
 def __len__(self):return len(self.context_rows)*len(self.token_columns)

def freeze_source_rows(source,contexts,tokens):
 # Specialize only the exact pinned source formula; subclasses and overridden
 # instance methods always use the validated generic enumeration below.
 fast=(type(source) is UnicodeEOSWordSource and getattr(source.next_probability,'__func__',None) is ORIGINAL_NEXT_PROBABILITY and source.alphabet_set==set(source.alphabet) and isinstance(source.alpha,(F,int)) and not isinstance(source.alpha,bool) and source.alpha>0 and type(source.counts) is defaultdict and all(type(row) is Counter and all(type(n) is int and n>=0 for n in row.values()) for row in source.counts.values()))
 ids={};rows=[];context_rows={};count_cache={};intern={}
 for ctx in contexts:
  if fast:
   counts=source.counts.get(ctx,{});key=tuple(counts.get(c,0) for c in tokens)
   # A foreign counted token would also affect next_probability's denominator.
   # Keep that denominator exactly, without silently dropping its contribution.
   key=(key,sum(counts.values()))
   if key in count_cache:
    context_rows[ctx]=count_cache[key]
    continue
   denominator=key[1]+source.alpha*len(tokens);row=tuple((n+source.alpha)/denominator for n in key[0])
  else:row=tuple(source.next_probability(ctx,c) for c in tokens)
  if any(not isinstance(p,(F,int)) or isinstance(p,bool) or p<=0 for p in row) or sum(row,F())!=1:raise ValueError('source transitions must be positive exact rationals summing to one')
  exact=tuple(intern.setdefault(F(p),F(p)) for p in row)
  if exact not in ids:ids[exact]=len(rows);rows.append(exact)
  context_rows[ctx]=ids[exact]
  if fast:count_cache[key]=ids[exact]
 return FrozenTransitionRows(MappingProxyType(context_rows),MappingProxyType({c:i for i,c in enumerate(tokens)}),tuple(rows),'PINNED_UNICODE_COUNT_ROWS' if fast else 'GENERIC_COMPLETE_VALIDATED_ROWS',len(intern))
