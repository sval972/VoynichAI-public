import hashlib
from tools.E991_ledger_io import canonical
def project(rows,p):
 out=[]
 for r in rows:
  n=len(out);assert type(r)is dict and type(r['ordinal'])==int and r['ordinal']==n
  count=r['stroke_count'];lex=r['stroke_count_lexeme'];assert type(count)==int and count in range(1,6)and type(lex)==str and 1<=len(lex)<=10 and all('0'<=c<='9'for c in lex)
  value=0
  for c in lex:value=value*10+ord(c)-48
  assert value==count and type(r['strokes'])==list and len(r['strokes'])==count
  h=r['header'];label=h['character'];assert type(label)==str and len(label)==1
  cp=ord(label);assert cp<55296 or cp>57343
  assert type(h['codepoint'])==int and h['codepoint']==cp and h['UTF8_hex']==label.encode('utf-8').hex()and h['role']=='trn'and type(h['writer_number'])==int and type(h['repetition'])==int and h['repetition']in (1,2)
  declared=[d for d in p['TRAIN_writer_declaration']if d['writer_number']==h['writer_number']];assert len(declared)==1 and declared[0]['site']==h['site']
  out.append(dict(ordinal=n,source_record_SHA256=hashlib.sha256(canonical(r)).hexdigest(),codepoint=cp,site=h['site'],writer=h['writer_number'],repetition=h['repetition'],groups=count))
 assert n+1==p['expected_records'];return out
def compute(rows,p):
 ordered=sorted(rows,key=lambda r:(r['writer'],r['codepoint'],r['repetition']));matched=[];controls=[];cursor=0;all_labels=None
 assert len(rows)==p['expected_records']
 while cursor<len(ordered):
  writer=ordered[cursor]['writer'];left=[];right=[];labels=[]
  while cursor<len(ordered)and ordered[cursor]['writer']==writer:
   assert cursor+1<len(ordered);a,b=ordered[cursor:cursor+2];assert a['writer']==b['writer']and a['codepoint']==b['codepoint']and a['repetition']==1 and b['repetition']==2 and(not labels or labels[-1]<a['codepoint'])
   labels.append(a['codepoint']);left.append(a);right.append(b);cursor+=2
  assert len(labels)==p['expected_labels']
  if all_labels is None:all_labels=labels
  else:assert all_labels==labels
  buckets=[[[]for _ in range(5)]for _ in range(2)];matrix=[0]*25
  for side,records in enumerate([left,right]):
   for r in records:buckets[side][r['groups']-1].append(r['ordinal'])
  for x in range(5):
   for y in range(5):matrix[5*x+y]=len(buckets[0][x])*len(buckets[1][y])
  for a,b in zip(left,right):
   matrix[5*(a['groups']-1)+b['groups']-1]-=1;matched.append(dict(writer=writer,codepoint=a['codepoint'],ordinals=[a['ordinal'],b['ordinal']],counts=[a['groups'],b['groups']],equal=a['groups']==b['groups'],difference=b['groups']-a['groups']))
  assert min(matrix)>=0;controls.append(dict(writer=writer,buckets=[[sorted(b)for b in t]for t in buckets],matrix=matrix))
 assert len(controls)==p['expected_writers']
 if len(controls)*len(all_labels)**2>p['logical_pair_cap']:return None
 return matched,controls
