"""Literal export inventory: Unicode properties are not historical glyph identity."""
from collections import Counter
import unicodedata
from src.imaging.qualified_lines import eligibility
DECLARED=frozenset([32]+list(range(0x5d0,0x5eb))+[0xfb4f])
EDITORIAL=frozenset('<>[]')

def character_fact(n):
 if type(n) is not int or not 0<=n<=0x10ffff or 0xd800<=n<=0xdfff:raise ValueError('Expected Unicode scalar')
 c=chr(n)
 return dict(codepoint=n,label=f'U+{n:04X}',unicode_name=unicodedata.name(c,'UNNAMED'),category=unicodedata.category(c),declared=n in DECLARED,editorial_delimiter=c in EDITORIAL)

def audit(lines,raw):
 if not isinstance(raw,bytes):raise TypeError('Original bytes required')
 if len(raw)>10000000 or len(lines)>10000:raise ValueError('Bounded audit required')
 counts=Counter();rows=[];occurrences=[];previous=-1
 for i,line in enumerate(lines):
  if line['line_index']!=i:raise ValueError('Literal source order required')
  strings=line['strings'];text_counts=Counter();spans=[]
  for j,s in enumerate(strings):
   a=s['content_byte_start'];b=s['content_byte_end']
   if s['string_index']!=j or type(a) is not int or type(b) is not int or not 0<=a<=b<=len(raw) or a<=previous:raise ValueError('Invalid or unordered literal span')
   literal=raw[a:b].decode('utf-8')
   if literal!=s['raw_content_utf8']:raise ValueError('Literal span mismatch')
   previous=b-1
   content=s['content']
   if not isinstance(content,str):raise TypeError('Decoded String required')
   cps=[ord(c) for c in content];[character_fact(n) for n in cps];text_counts.update(cps);counts.update(cps)
   spans.append(dict(string_index=j,string_id=s['string_id'],content_byte_start=a,content_byte_end=b,raw_content_utf8=literal,decoded_codepoints=cps,quote=s['quote']))
   editorial=any(c in EDITORIAL for c in content)
   for pos,n in enumerate(cps):
    if n not in DECLARED:occurrences.append(dict(line_index=i,line_id=line['line_id'],string_index=j,decoded_position=pos,codepoint=n,string_has_editorial_delimiter=editorial))
  e=eligibility(strings);outside=sorted(n for n in text_counts if n not in DECLARED)
  candidate=(len(strings)==1 and not e['eligible'] and bool(outside) and all(unicodedata.category(chr(n))[0] in ('P','Z') for n in outside) and not any(chr(n) in EDITORIAL for n in text_counts) and any(0x5d0<=n<=0x5ea or n==0xfb4f for n in text_counts))
  rows.append(dict(line_index=i,line_id=line['line_id'],strings=spans,string_count=len(strings),decoded_codepoint_count=sum(text_counts.values()),outside_codepoints=outside,eligibility=e,punctuation_spacing_only_candidate=candidate))
 inventory=[dict(**character_fact(n),count=k,lines=sum(any(n in s['decoded_codepoints'] for s in row['strings']) for row in rows)) for n,k in sorted(counts.items())]
 return dict(unicode_database_version=unicodedata.unidata_version,rows=rows,inventory=inventory,outside_occurrences=occurrences,lines=len(rows),strings=sum(row['string_count'] for row in rows),decoded_codepoints=sum(counts.values()),eligible_lines=sum(row['eligibility']['eligible'] for row in rows),candidate_lines=sum(row['punctuation_spacing_only_candidate'] for row in rows),source_labels_changed=False)
