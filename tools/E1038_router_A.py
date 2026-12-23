import re,hashlib
from collections import Counter,defaultdict
HEADER=re.compile(rb'WORD[ \t]+([^ \t]{1,16})[ \t]+(trn|tst)_(UJI|UPV)_W([0-9]{2})-(01|02)[ \t]*')
def route(raw,limits):
 if type(raw)is not bytes or len(raw)>limits['source_cap']:raise ValueError('whole source bytes cap')
 parts=raw.split(b'\n');lines=[p+b'\n'for p in parts[:-1]]
 if parts[-1]:lines.append(parts[-1])
 if len(lines)>limits['line_cap']:raise ValueError('line count cap')
 ledger=[];selected=[];position=output=0;current=None;counts=Counter();writers=defaultdict(lambda:dict(sites=set(),roles=set(),records=0))
 for i,line in enumerate(lines):
  if len(line)>limits['line_byte_cap']:raise ValueError('raw line cap')
  content=line[:-2]if line.endswith(b'\r\n')else line[:-1]if line.endswith(b'\n')else line;stripped=content.strip(b' \t');role=writer=site=repetition=None;begin=end=None
  if not stripped:kind='OPAQUE_BLANK'
  elif stripped.startswith(b'//'):kind='OPAQUE_COMMENT'
  else:
   first=re.match(rb'[^ \t]+',stripped)[0]
   if first==b'WORD':
    m=HEADER.fullmatch(stripped)
    if m is None:raise ValueError('malformed WORD directive')
    role=m[2].decode('ascii');site=m[3].decode('ascii');writer=int(m[4]);repetition=int(m[5])
    if not 1<=writer<=60:raise ValueError('writer label range')
    current=role;kind='TRAIN_HEADER'if role=='trn'else'TST_HEADER_ROUTING_METADATA_ONLY';counts[role]+=1;w=writers[writer];w['sites'].add(site);w['roles'].add(role);w['records']+=1
   else:
    if current is None:raise ValueError('unassigned noncomment bytes')
    role=current;kind='TRAIN_BODY_OPAQUE'if role=='trn'else'TST_BODY_OPAQUE'
   if role=='trn':begin=output;selected.append(line);output+=len(line);end=output
  ledger.append(dict(line_index=i,start=position,end=position+len(line),raw_bytes=len(line),raw_SHA256=hashlib.sha256(line).hexdigest(),kind=kind,role=role,writer_number=writer,site=site,repetition=repetition,TRAIN_output_start=begin,TRAIN_output_end=end));position+=len(line)
 assert position==len(raw);rows=[dict(writer_number=n,sites=sorted(w['sites']),roles=sorted(w['roles']),records=w['records'])for n,w in sorted(writers.items())];metadata=dict(headers=sum(counts.values()),trn_records=counts['trn'],tst_records=counts['tst'],writers=rows)
 return metadata,ledger,b''.join(selected)
