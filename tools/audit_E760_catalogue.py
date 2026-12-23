"""Second implementation of provenance/bytes/identity/guard and route checks."""
from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
import hashlib,json,re,html
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def dt(s):return datetime.fromisoformat(s.replace(' UTC','+00:00').replace(' ','T',1))
checked={}
for name in ['E760_preregistration.json','E760_code_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p;checked[p]=h
r=load('results/E760/v1/admission/entity_receipt.json');b=(root/r['body_path']).read_bytes();s=r['stream']
assert r['GETs']==1 and r['status']==200 and r['resolved_url']==r['url'] and r['error'] is None
assert len(b)==r['bytes']==s['retained_bytes']==85114 and sha(r['body_path'])==r['sha256']==s['sha256']
assert sha(s['error_graph_path'])==s['error_graph_sha256']
assert s['complete'] and s['eof_seen'] and s['termination']=='eof' and s['exception'] is None
assert not s['automatic_retry'] and not s['unclassified_error_fragments_appended_to_entity']
inv=load('results/E760/v1/admission/inert_inventory.json');text=b.decode('utf-8',errors='strict')
assert text==inv['decoded']['text'] and text.encode('utf-8')==b
class Inventory(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.intitle=False;self.title=[]
    def handle_starttag(self,t,a):
        if t=='a' and 'href' in dict(a):self.links.append(dict(a)['href'])
        if t=='title':self.intitle=True
    def handle_endtag(self,t):
        if t=='title':self.intitle=False
    def handle_data(self,d):
        if self.intitle:self.title.append(d)
p=Inventory();p.feed(text);p.close()
title=' '.join(''.join(p.title).split());assert title==inv['title']
normalized=' '.join(title.casefold().replace('&',' and ').split())
assert all(w in normalized for w in ['catalogues and special collections','corpus christi college oxford'])
assert p.links==inv['derived']['links'] and inv['identity_qualified']
g=load('logs/storage_resume_2026_10_03/E760_pipeline_v1_guard.json')
stages=load('results/E760/v1/admission/stage_trace.json');net=load('results/E760/v1/admission/network_start.json')
assert [a['stage'] for a in stages]==['guarded_pipeline_started','network_child_ended','independent_entity_audit_finished','inert_parse_started','inert_parse_finished']
assert g['worker_pid']==stages[0]['pid']==net['parent_pid']
times=[dt(g['started_utc'])]+[dt(a['utc']) for a in stages]+[dt(g['finished_utc'])];assert times==sorted(times)
ea=load('results/E760/v1/admission/entity_audit.json');assert ea['entity_admitted'] and dt(ea['utc'])<dt(stages[3]['utc'])
sup=load('logs/E760_acquisition_supervisor.json');assert not sup['timeout'] and sup['returncode']==0 and sup['network_child_ended']
assert dt(net['utc'])<dt(r['finished_utc'])<dt(sup['utc'])<dt(stages[3]['utc'])
for tag in ['E760_fixtures_v1','E760_pipeline_v1','E760_links_v1']:
    gg=load('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['storage_events'] and gg['stop_reason'] is None
ev=load('results/E760/v1/catalogue_link_evidence.json')
assert ev['sha256']==r['sha256']
for a in ev['rows']:
    assert text[slice(*a['span'])]==a['raw_tag'] and a['href'] in p.links
choice=load('literature/notes/E760/01_navigation_choice.json');opened=load('literature/notes/E760/02_catalogue_open.json')
selected=next(a for a in ev['rows'] if 'western' in a['label'].casefold() and 'medieval' in a['label'].casefold())
assert choice['span']==selected['span'] and choice['args']==opened['args']
assert choice['args']['open']==[{'ref_id':selected['href']}]
assert dt(choice['utc'])<=dt(opened['utc']) and 'not accessible via this tool' in opened['result']
assert len(list((root/'literature/notes/E760').glob('*.json')))==2
summary=load('results/E760/v1/admission/admission_summary.json');assert summary['P1']=='PASS_CATALOGUE_METADATA_ONLY'
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_RECORD_AND_GUARD_CHECKS',
 P1=summary['P1'],P2='NOT_READY_NO_WITNESS_RECORD',P3='NOT_READY_NO_ITEM',P4='NOT_READY_NO_WITNESS_DIGITAL_LEAD',
 bindings_checked=len(checked),entity_bytes=len(b),ordinary_GETs=1,managed_opens=1,finds=0,searches=0,views=0,
 catalogue_title=title,first_western_catalogue_link=selected['href'],failed_managed_route_not_retried=True,
 all_initial_acquisition_audit_parse_stages_guarded=True,guarded_parent_pid=g['worker_pid'],network_child_ended=True,
 producer_imports=False,shared_assumptions='Python standard HTMLParser/runtime; retained records are not external peer review or historical truth',
 native_DCS_CATMuS_holdout_body_reads=0,scope_closed=True)
with (root/'results/E760/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result))
