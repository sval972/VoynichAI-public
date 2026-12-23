import hashlib,re
from tools.E991_ledger_io import canonical
def project(rows,p):
 out=[];sites={d['writer_number']:d['site']for d in p['TRAIN_writer_declaration']}
 for i,r in enumerate(rows):
  h=r['header'];g=r['stroke_count'];assert type(r['ordinal'])is int and r['ordinal']==i and type(g)is int and 1<=g<=5 and type(r['stroke_count_lexeme'])is str and re.fullmatch('[0-9]{1,10}',r['stroke_count_lexeme'])and int(r['stroke_count_lexeme'])==g and type(r['strokes'])is list and len(r['strokes'])==g
  assert type(h['character'])is str and len(h['character'])==1 and not 55296<=ord(h['character'])<=57343 and type(h['codepoint'])is int and h['codepoint']==ord(h['character'])and h['UTF8_hex']==h['character'].encode('utf8').hex()and h['role']=='trn'and type(h['writer_number'])is int and h['writer_number']in sites and h['site']==sites[h['writer_number']]and type(h['repetition'])is int and h['repetition']in [1,2]
  out.append(dict(ordinal=i,source_record_SHA256=hashlib.sha256(canonical(r)).hexdigest(),codepoint=h['codepoint'],site=h['site'],writer=h['writer_number'],repetition=h['repetition'],groups=g))
 assert len(out)==p['expected_records'];return out
def compute(rows,p):
 index={};labels=set();writers=set()
 for r in rows:
  key=(r['writer'],r['codepoint'],r['repetition']);assert key not in index;index[key]=r;labels.add(r['codepoint']);writers.add(r['writer'])
 assert len(writers)==p['expected_writers']and len(labels)==p['expected_labels']and len(index)==2*len(writers)*len(labels)and set(index)=={(w,c,t)for w in writers for c in labels for t in [1,2]}
 comparisons=len(writers)*len(labels)**2
 if comparisons>p['logical_pair_cap']:return None
 matched=[];controls=[]
 for w in sorted(writers):
  buckets=[[[]for _ in range(5)]for _ in range(2)];matrix=[0]*25
  for c in sorted(labels):
   a=index[w,c,1];b=index[w,c,2];matched.append(dict(writer=w,codepoint=c,ordinals=[a['ordinal'],b['ordinal']],counts=[a['groups'],b['groups']],equal=a['groups']==b['groups'],difference=b['groups']-a['groups']))
   for r in [a,b]:buckets[r['repetition']-1][r['groups']-1].append(r['ordinal'])
  for c in sorted(labels):
   for d in sorted(labels):
    if c!=d:matrix[5*(index[w,c,1]['groups']-1)+index[w,d,2]['groups']-1]+=1
  controls.append(dict(writer=w,buckets=[[sorted(b)for b in t]for t in buckets],matrix=matrix))
 return matched,controls
