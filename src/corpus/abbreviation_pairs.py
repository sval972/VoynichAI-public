"""E013 conservative explicit abbreviation spans and source-contiguous runs."""
from collections import Counter
import hashlib,math
from src.corpus.structured_tei import Node,TEI,MENOTA
T=TEI+'|';M=MENOTA+'|'

def text_hash(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()

def split_markers(node,marker):
 chunks=[''];spans=[]
 def visit(n,in_marker=False):
  for c in n.children:
   if isinstance(c,str):chunks[-1]+=c;continue
   if c.tag==T+marker:
    if any(x.tag not in [T+'hi',T+'seg'] for x in c.elements()):raise ValueError('nested_or_unsupported_marker')
    value=c.text()
    if not value:raise ValueError('empty_marker')
    spans.append({'text':value,'source_path':c.path,'byte_start':c.start,'byte_end':c.end});chunks.append('')
   elif c.tag in [T+'hi',T+'seg']:visit(c)
   else:raise ValueError('unexpected_variant_markup')
 visit(node);return chunks,spans

def align(node,record):
 out={'record_id':record['record_id'],'source_path':record['source_path'],'byte_start':record['byte_start'],'byte_end':record['byte_end'],
 'page_event_path':record['page_event_path'],'line_event_path':record['line_event_path'],'physical_label':record['physical_start'],
 'source_flags':record['flags'],'status':'excluded','reason':None}
 if record['flags']:out['reason']='E012_flags';return out
 vs={k:next(x for x in node.elements() if x.tag==M+k) for k in ['facs','dipl']}
 try:
  fc,fs=split_markers(vs['facs'],'am');dc,ds=split_markers(vs['dipl'],'ex')
 except ValueError as e:out['reason']=str(e);return out
 if len(fs)!=len(ds):out['reason']='marker_count_mismatch';return out
 if fc!=dc:out['reason']='outside_text_mismatch';return out
 out.update(status='accepted',reason=None,facs=vs['facs'].text(),dipl=vs['dipl'].text(),outside_chunks=fc,spans=[{'facs':a,'dipl':b} for a,b in zip(fs,ds)])
 out['class']='unchanged' if not fs else ('marked_unchanged' if out['facs']==out['dipl'] else 'marked_changed')
 assert out['facs'] and out['dipl']
 for level in ['facs','dipl']:
  rebuilt=''.join(fc[i]+s[level]['text'] for i,s in enumerate(out['spans']))+fc[-1]
  assert rebuilt==out[level]
 return out

def build(root,records):
 bystart={r['byte_start']:r for r in records};rows=[];events=[]
 body=next(n for n in root.elements() if n.tag==T+'body')
 def barrier(reason,path):events.append({'kind':'barrier','reason':reason,'source_path':path})
 def visit(n):
  if n.tag==T+'w':
   row=align(n,bystart[n.start]);rows.append(row);events.append({'kind':'word','record_id':row['record_id']});return
  transparent=n.tag in [T+'body',T+'name']
  if not transparent:barrier('enter:'+n.tag,n.path)
  for c in n.children:
   if isinstance(c,Node):visit(c)
   elif c.strip():barrier('outside_word_text',n.path)
  if not transparent:barrier('exit:'+n.tag,n.path)
 visit(body)
 assert len(rows)==len(records) and [r['record_id'] for r in rows]==[r['record_id'] for r in records]
 runs=[];active=[];key=None;byid={r['record_id']:r for r in rows}
 def flush():
  nonlocal active,key
  if active:runs.append({'run_id':'run'+str(len(runs)),'page_event_path':key[0],'line_event_path':key[1],'record_ids':active})
  active=[];key=None
 for event in events:
  if event['kind']=='barrier':flush();continue
  row=byid[event['record_id']]
  if row['status']!='accepted':flush();continue
  newkey=(row['page_event_path'],row['line_event_path']);assert all(newkey)
  if newkey!=key:flush();key=newkey
  active.append(row['record_id'])
 flush();return rows,events,runs

def entropy(counts):
 n=sum(counts.values());return -math.fsum(v/n*math.log2(v/n) for v in counts.values()) if n else None

def conditional(pairs):
 prev=Counter()
 for (a,b),n in pairs.items():prev[a]+=n
 total=sum(pairs.values())
 return math.fsum(n/total*math.log2(prev[a]/n) for (a,b),n in pairs.items()) if total else None

def token_stats(tokens):
 words=Counter(tokens);chars=Counter(c for t in tokens for c in t);pairs=Counter(p for t in tokens for p in zip(t,t[1:]));n=len(tokens);nc=sum(chars.values())
 return {'tokens':n,'codepoints':nc,'mean_codepoints':nc/n if n else None,'distinct_tokens':len(words),'distinct_fraction':len(words)/n if n else None,
  'unigram_entropy_bits':entropy(chars),'within_pairs':sum(pairs.values()),'within_conditional_entropy_bits':conditional(pairs),
  'counts':{'tokens_sha256':[[text_hash(t),v] for t,v in sorted(words.items(),key=lambda x:text_hash(x[0]))],
  'codepoints':[[c,v] for c,v in sorted(chars.items())],'within_pairs':[[a,b,v] for (a,b),v in sorted(pairs.items())]}}

def public_row(row):
 out={k:v for k,v in row.items() if k not in ['facs','dipl','outside_chunks','spans']}
 if row['status']=='accepted':
  out['forms']={k:{'sha256':text_hash(row[k]),'codepoints':len(row[k])} for k in ['facs','dipl']}
  out['outside_chunks']=[{'sha256':text_hash(x),'codepoints':len(x)} for x in row['outside_chunks']]
  out['spans']=[{k:{a:b for a,b in v.items() if a!='text'}|{'sha256':text_hash(v['text']),'codepoints':len(v['text'])} for k,v in s.items()} for s in row['spans']]
 return out
