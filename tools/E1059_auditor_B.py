import os,re
from pathlib import Path
from tools import E1059_io as io
from tools.E1000_frame_B import decode
from tools.E1059_context_B import validate,text_check

def select(raw,s):
 v=decode(raw)
 if type(s['path'])is not list or not s['path']or type(s['expected'])is not int:raise ValueError('selector')
 for part in s['path']:
  if isinstance(v,dict):
   if type(part)is not str or part in ('.','..')or part not in v:raise ValueError('object selector')
  elif isinstance(v,list):
   if type(part)is not int or part<0 or part>=len(v):raise ValueError('array selector')
  else:raise ValueError('scalar traversal')
  v=v[part]
 if s['operation']=='value':n=v
 elif s['operation']=='length':
  if type(v)is not list:raise ValueError('list length')
  n=sum(1 for _ in v)
 elif s['operation']=='count_true':
  if type(v)is not list or type(s.get('field'))is not str:raise ValueError('field tally')
  false=0
  for row in v:
   if type(row)is not dict or s['field']not in row or type(row[s['field']])is not bool:raise ValueError('boolean only')
   if row[s['field']]is False:false+=1
  n=len(v)-false
 else:raise ValueError('operation')
 if type(n)is not int or n!=s['expected']:raise ValueError('known integer/type')
 return n

def links(text,where):
 count=0
 for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',text):
  target=target.split('#',1)[0]
  if not target or re.match('[A-Za-z][A-Za-z0-9+.-]*:',target):continue
  path=(where/target).resolve();assert path.is_relative_to(io.R)and path.is_file();count+=1
 return count

def audit(p):
 validate(io.context(p));old=decode(io.local(p['prior_claims']).read_bytes());claims=decode(io.local(p['artifact_root']+'/claims.json').read_bytes());new=decode(io.local(p['artifact_root']+'/new_claims.json').read_bytes());assert len(old)==p['inherited_claims']and len(new)==p['new_claims']and claims==old+new and claims[:len(old)]==old
 assert len({c['id']for c in claims})==len(claims)and[c['id']for c in new]==['C'+str(len(old)+1+i)for i in range(len(new))];known={}
 for actual,spec in zip(new,p['claims']):
  assert{k:actual[k]for k in spec}==spec;value=select(io.local(spec['source']).read_bytes(),spec);assert type(actual['value'])is int and actual['value']==value and actual['source_sha256']==io.sha(spec['source']);known[actual['label']]=actual
 paper=io.local(p['new_paper']);assert{x.name for x in paper.iterdir()if x.is_file()}=={'manuscript.md','claim_table.md','lineage_manifest.json'};text=(paper/'manuscript.md').read_text(encoding='utf8');pieces=re.split(r'(\{\{[A-Z0-9_]+\}\})',io.local(p['template']).read_text(encoding='utf8'));rebuilt=[]
 for part in pieces:
  if part.startswith('{{')and part.endswith('}}'):
   c=known[part[2:-2]];rebuilt.append(format(c['value'],',')+' ('+c['id']+')')
  else:rebuilt.append(part)
 assert ''.join(rebuilt)==text and '{{'not in text and '}}'not in text;text_check(text);matches=re.findall(r'([0-9][0-9,]*) \((C[0-9]+)\)',text);byid={c['id']:c for c in new};assert len(matches)==len(new)and{c for _,c in matches}==set(byid)
 for number,c in matches:assert number==format(byid[c]['value'],',')
 scrub=re.sub(r'[0-9][0-9,]* \(C[0-9]+\)','',text);scrub=re.sub(r'\b(?:E|OP|C)[0-9]+\b|v[0-9]+\.[0-9]+','',scrub);assert re.search(r'(?<![\w.])[0-9]+(?![\w.])',scrub)is None
 table=(paper/'claim_table.md').read_bytes();prefix=io.local(p['old_paper']+'/claim_table.md').read_bytes();assert table.startswith(prefix);tail='\n\n### v0.21 additions\n\n| Claim | Value | Scope | Frozen source |\n|---|---:|---|---|\n'
 for c in new:
  rel=os.path.relpath(io.local(c['source']),paper).replace('\\','/');tail+='| '+c['id']+' | '+str(c['value'])+' | '+c['description']+' | ['+c['source']+']('+rel+') |\n'
 assert table==prefix+tail.encode();lineage=decode((paper/'lineage_manifest.json').read_bytes());assert lineage['prior_files_unchanged']==p['old_files']and lineage['prior_claims_SHA256']==io.sha(p['prior_claims'])and lineage['new_complete_claims_SHA256']==io.sha(p['artifact_root']+'/claims.json')and lineage['old_claim_table_byte_prefix_preserved']is True and lineage['old_figures_copied']==0 and lineage['new_empirical_experiment']is lineage['new_figure']is lineage['published']is False
 for path,h in p['old_files'].items():assert io.sha(path)==h
 nlinks=links(text,paper)+links(table.decode('utf8'),paper);return dict(inherited_claims=len(old),new_claims=len(new),total_claims=len(claims),earlier_files_byte_unchanged=len(p['old_files']),old_claim_table_prefix_exact=True,selected_context_constraints_pass=True,local_links_checked=nlinks,new_display_instances=len(matches),no_new_empirical_experiment_or_figure=True,same_agent_not_external_scholarly_review=True)
