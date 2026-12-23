"""Invented E187 cases, no corpus/source acquisition or manuscript scoring."""
from src.statistics.literal_pair_allocation import checked_rows

def case_rows():
 cases={'between_lines':[['a','a','a','a'],['b','b','b','b']], 'mixed_lines':[['a','b','a','b'],['b','a','b','a']], 'ordered_line':[['a','a','b','b','a','b']], 'singleton_immobile':[['aa'],['a','a'],['bb']], 'unequal_lines':[['a','b','a'],['b','a','b','a','b']], 'two_pages':[['a','a','a','a'],['b','b','b','b'],['a','b','b','a']]};out={}
 for name,lines in cases.items():
  rows=[]
  for j,words in enumerate(lines):
   page='P2' if name=='two_pages' and j==2 else 'P1';locus=f'{page}.L{j+1}'
   for i,w in enumerate(words):rows.append(dict(page=page,locus_id=locus,token_index=i,token=w))
  out[name]=checked_rows(rows)
 return out
