import os,re
from tools import E1059_io as io
from tools.E1059_contract_A import resolve,render
from tools.E1059_context_A import validate,text_check

def build(p):
 validate(io.context(p));old=io.read(p['prior_claims']);assert type(old)is list and len(old)==p['inherited_claims'];root=io.local(p['artifact_root']);root.mkdir(exist_ok=True,parents=True);new=[]
 for s in p['claims']:new.append(dict(**s,value=resolve(io.local(s['source']).read_bytes(),s),source_sha256=io.sha(s['source'])))
 assert len(new)==p['new_claims'];io.write(p['artifact_root']+'/claims.json',old+new);io.write(p['artifact_root']+'/new_claims.json',new);io.write(p['artifact_root']+'/ledger_before_prose.json',dict(utc=io.now(),creator_pid=os.getpid(),claims_SHA256=io.sha(p['artifact_root']+'/claims.json'),ledger_complete_before_prose=True));text=render(io.local(p['template']).read_text(encoding='utf8'),new);text_check(text);paper=io.local(p['new_paper']);paper.mkdir(exist_ok=False,parents=True);(paper/'manuscript.md').open('xb').write(text.encode('utf8'));prefix=io.local(p['old_paper']+'/claim_table.md').read_bytes();extra='\n\n### v0.21 additions\n\n| Claim | Value | Scope | Frozen source |\n|---|---:|---|---|\n'
 for c in new:
  relative=os.path.relpath(io.local(c['source']),paper).replace('\\','/');extra+='| '+c['id']+' | '+str(c['value'])+' | '+c['description']+' | ['+c['source']+']('+relative+') |\n'
 (paper/'claim_table.md').open('xb').write(prefix+extra.encode('utf8'));io.write(p['new_paper']+'/lineage_manifest.json',dict(status='RETROSPECTIVE_INTERNAL_EDITION',prior_files_unchanged=p['old_files'],prior_claims=p['prior_claims'],prior_claims_SHA256=io.sha(p['prior_claims']),new_complete_claims=p['artifact_root']+'/claims.json',new_complete_claims_SHA256=io.sha(p['artifact_root']+'/claims.json'),old_claim_table_byte_prefix_preserved=True,old_figures_copied=0,new_figure=False,new_empirical_experiment=False,published=False));return dict(inherited_claims=len(old),new_claims=len(new),total_claims=len(old+new),new_display_instances=len(re.findall(r'[0-9][0-9,]* \(C[0-9]+\)',text)))
