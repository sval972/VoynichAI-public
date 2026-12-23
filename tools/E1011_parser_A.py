import re
from decimal import Decimal
from fractions import Fraction
from tools.E1011_common import Grammar,Bound,failure
NUMBER=re.compile(rb'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')
def number(token):
 if len(token)>128:raise Bound('token_bytes')
 if not NUMBER.fullmatch(token):raise Grammar('number')
 text=token.decode('ascii');coefficient=re.split('[eE]',text)[0];exponent=int(re.split('[eE]',text)[1]) if re.search('[eE]',text) else 0
 if sum(c.isdigit() for c in coefficient)>64:raise Bound('coefficient_digits')
 if abs(exponent)>100:raise Bound('explicit_exponent')
 if abs(exponent-(len(coefficient.split('.')[1]) if '.' in coefficient else 0))>164:raise Bound('effective_exponent')
 return list(Decimal(text).as_integer_ratio())
def parse(raw):
 lines=[];offset=0;points=[];groups=[];block=-1;in_block=0
 try:
  if len(raw)>65536:raise Bound('file_bytes')
  if not raw:raise Grammar('empty')
  for i,line in enumerate(raw.splitlines(keepends=True)):
   if line.endswith(b'\r\n'):body=line[:-2];ending='CRLF'
   elif line.endswith(b'\n'):body=line[:-1];ending='LF'
   else:raise Grammar('line_ending')
   if b'\r' in body or b'\n' in body:raise Grammar('line_ending')
   if i==0:
    if body!=b'START':raise Grammar('initial_START')
    kind='START';values=None
   elif body==b'BREAK':
    if not in_block:raise Grammar('empty_block')
    kind='BREAK';values=None;groups.append(in_block);in_block=0
   else:
    tokens=body.split(b',')
    if len(tokens)!=3:raise Grammar('three_fields')
    values=[number(t) for t in tokens]
    if len(points)>=4096:raise Bound('point_count')
    if not in_block:block+=1
    in_block+=1;kind='ROW';points.append((block,values[2]));
   lines.append(dict(line=i,offset=offset,bytes=len(line),ending=ending,raw_hex=line.hex(),kind=kind,block=block if i else None,values=values,lexemes=[t.decode('ascii') for t in body.split(b',')] if kind=='ROW' else None));offset+=len(line)
  if in_block or not groups:raise Grammar('final_BREAK')
  times=[Fraction(*t) for _,t in points];gaps={times[i]-times[i-1] for i in range(1,len(times)) if points[i][0]==points[i-1][0] and times[i]>times[i-1]}
  summary=dict(bytes=offset,lines=len(lines),rows=len(points),blocks=len(groups),block_rows=groups,field3_nonnegative=all(t>=0 for t in times),field3_nondecreasing=all(a<=b for a,b in zip(times,times[1:])),distinct_positive_within_block_gaps=len(gaps))
  return dict(grammar=True,lines=lines,summary=summary,error=None,complete_accounting=offset==len(raw))
 except (Grammar,Bound) as e:return failure(lines,offset,e)
