from math import gcd
from tools.E1011_common import Grammar,Bound,failure
def number(token):
 if len(token)>128:raise Bound('token_bytes')
 n=len(token);i=0;sign=1;digits=[];after=0
 if i<n and token[i] in (43,45):sign=-1 if token[i]==45 else 1;i+=1
 while i<n and 48<=token[i]<=57:digits.append(token[i]-48);i+=1
 if i<n and token[i]==46:
  i+=1
  while i<n and 48<=token[i]<=57:digits.append(token[i]-48);after+=1;i+=1
 if not digits:raise Grammar('number')
 exponent=0
 if i<n and token[i] in (69,101):
  i+=1;es=1
  if i<n and token[i] in (43,45):es=-1 if token[i]==45 else 1;i+=1
  start=i
  while i<n and 48<=token[i]<=57:exponent=exponent*10+token[i]-48;i+=1
  if i==start:raise Grammar('number')
  exponent*=es
 if i!=n:raise Grammar('number')
 if len(digits)>64:raise Bound('coefficient_digits')
 if abs(exponent)>100:raise Bound('explicit_exponent')
 power=exponent-after
 if abs(power)>164:raise Bound('effective_exponent')
 coefficient=0
 for d in digits:coefficient=coefficient*10+d
 top=coefficient*sign*(10**power if power>=0 else 1);bottom=10**(-power) if power<0 else 1;g=gcd(top,bottom)
 return [top//g,bottom//g]
def parse(raw):
 lines=[];offset=0;block=-1;active=0;groups=[];times=[]
 try:
  if len(raw)>65536:raise Bound('file_bytes')
  if not raw:raise Grammar('empty')
  while offset<len(raw):
   end=raw.find(b'\n',offset)
   if end<0:raise Grammar('line_ending')
   line=raw[offset:end+1];body=raw[offset:end];ending='LF'
   if body.endswith(b'\r'):body=body[:-1];ending='CRLF'
   if 13 in body or 10 in body:raise Grammar('line_ending')
   number_line=len(lines);values=None;lexemes=None
   if number_line==0:
    if body!=b'START':raise Grammar('initial_START')
    kind='START'
   elif body==b'BREAK':
    if active==0:raise Grammar('empty_block')
    kind='BREAK';groups.append(active);active=0
   else:
    fields=[];last=0
    for j,c in enumerate(body):
     if c==44:fields.append(body[last:j]);last=j+1
    fields.append(body[last:])
    if len(fields)!=3:raise Grammar('three_fields')
    values=[number(t) for t in fields]
    if len(times)>=4096:raise Bound('point_count')
    if active==0:block+=1
    active+=1;kind='ROW';times.append((block,values[2]));lexemes=[t.decode('ascii') for t in fields]
   lines.append(dict(line=number_line,offset=offset,bytes=len(line),ending=ending,raw_hex=line.hex(),kind=kind,block=block if number_line else None,values=values,lexemes=lexemes));offset=end+1
  if active or not groups:raise Grammar('final_BREAK')
  nonnegative=True;ordered=True;gaps=set()
  for j,(group,(n,d)) in enumerate(times):
   if n<0:nonnegative=False
   if j:
    pg,(pn,pd)=times[j-1];delta=n*pd-pn*d
    if delta<0:ordered=False
    if group==pg and delta>0:
     denominator=d*pd;g=gcd(delta,denominator);gaps.add((delta//g,denominator//g))
  summary=dict(bytes=offset,lines=len(lines),rows=len(times),blocks=len(groups),block_rows=groups,field3_nonnegative=nonnegative,field3_nondecreasing=ordered,distinct_positive_within_block_gaps=len(gaps))
  return dict(grammar=True,lines=lines,summary=summary,error=None,complete_accounting=offset==len(raw))
 except (Grammar,Bound) as e:return failure(lines,offset,e)
