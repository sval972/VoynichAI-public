from pathlib import Path
import sys,copy,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
from tools.E962_qualification_helpers import Q,TEXT,packet,decisions,reading
Q=Q+'/v2'
from tools.E962_headers_A import decide as HA
from tools.E962_headers_B import decide as HB
from tools.E962_project_A import project as PA
from tools.E962_project_B import project as PB
from tools.E962_claims_A import check as CA
from tools.E962_claims_B import check as CB
from tools.E962_ledger_assembly import assemble
from tools.E962_driver import run
from tools.E918_controller import pack
def rejects(f):
 try:f()
 except (ValueError,TypeError,KeyError,AssertionError,UnicodeError,OverflowError):return True
 raise AssertionError('expected refusal')
cases=[];hc=[];base=[['Content-Type','text/html; charset=utf-8']]
headercases=[(200,base,'HEADER_READY'),(200,[],'NOT_READY_MIME'),(302,base,'NOT_READY_STATUS'),(True,base,'NOT_READY_STATUS'),(200,[['Content-Type','image/png']],'NOT_READY_MIME')]
for v in ['text/html','TEXT/HTML; CHARSET="UTF-8"','application/xhtml+xml; charset=windows-1252','text/html; charset=iso-8859-1','text/html; foo="a;b"']:
 headercases.append((200,[['Content-Type',v]],'HEADER_READY'))
for v in ['text/html; charset=utf8','text/html; charset=ascii','text/html; charset=utf-8; charset=utf-8','text/html; charset*=utf-8','text/html; charset="utf-8','text/html; charset=','text/html; charset','text/html; charset="utf\\-8"']:
 headercases.append((200,[['Content-Type',v]],'NOT_READY_CHARSET'))
for k,v,s in [('Content-Type','text/html','NOT_READY_HEADER_DUPLICATE'),('Content-Encoding','gzip','NOT_READY_ENCODING'),('Content-Length',str(2**20+1),'NOT_READY_LENGTH'),('Content-Length','-1','NOT_READY_LENGTH'),('Content-Length','١','NOT_READY_LENGTH'),('Content-Length','1, 1','NOT_READY_LENGTH'),('Transfer-Encoding','gzip','NOT_READY_LENGTH')]:headercases.append((200,base+[[k,v]],s))
for k,v in [('Content-Encoding','identity'),('Content-Length','0'),('Transfer-Encoding','chunked')]:headercases.append((200,base+[[k,v],[k,v]],'NOT_READY_HEADER_DUPLICATE'))
headercases.extend([(200,base+[['Transfer-Encoding','chunked'],['Content-Length','1']],'NOT_READY_LENGTH'),(200,[['bad key','x']],'NOT_READY_HEADER_SCHEMA'),(200,[['Content-Type','text/html\r\nx']],'NOT_READY_HEADER_SCHEMA'),(200,[['Content-Type','têxt/html']],'NOT_READY_MIME')])
for i,(s,h,want)in enumerate(headercases):
 x,y=HA(s,h),HB(s,h);assert x==y and x['status']==want,(i,x,y,want);hc.append(dict(case=i,status=want))
sourcecases=[('positive',{},'COMPLETE_ENTITY',True),('negative',{'text':'a harmless owned page'},'COMPLETE_ENTITY',False),('redirect',{'status':302},'NOT_READY_STATUS',None),('mime',{'headers':[['Content-Type','image/png']]},'NOT_READY_MIME',None),('encoding',{'headers':base+[['Content-Encoding','gzip']]},'NOT_READY_ENCODING',None),('duplicate',{'headers':base+base},'NOT_READY_HEADER_DUPLICATE',None),('known_cap',{'headers':base+[['Content-Length',str(2**20+1)]]},'NOT_READY_LENGTH',None),('transport',{'transport':True},'TRANSPORT_ERROR',None),('read_timeout',{'read_error':'timeout'},'READ_ERROR',None),('partial',{'read_error':'partial'},'READ_ERROR',None),('overflow',{'text':'z'*(2**20+1)},'PARTIAL_ENTITY_OVER_CAP',None),('length_mismatch',{'headers':base+[['Content-Length','999']]},'PARTIAL_ENTITY_LENGTH_MISMATCH',None),('decode',{'hex':'ff'},'COMPLETE_ENTITY',None),('close',{'close_error':True},'COMPLETE_ENTITY',True),('url',{'url':'https://owned.invalid/'},'REPORTED_URL_MISMATCH',None),('latin1',{'text':'Borg cipher é','encoding':'latin1','headers':[['Content-Type','text/html; charset=iso-8859-1']]},'COMPLETE_ENTITY',True),('cp1252',{'hex':'426f7267206369706865722093','headers':[['Content-Type','text/html; charset=windows-1252']]},'COMPLETE_ENTITY',True)]
packets={}
for name,c,status,pred in sourcecases:
 p,v,o=packet(Q+'/source_'+name,c);assert v['source_status']==status;assert o.response.closed or c.get('transport');x,y=PA(p),PB(p);assert x==y and x['prediction_pass']is pred,name
 if status.startswith('NOT_READY')or status=='REPORTED_URL_MISMATCH':assert o.response.reads==[]and not io.local(p).with_name('entity.bin').exists()
 cases.append(dict(name=name,status=status,primary=pred));packets[name]=p
assert io.local(packets['positive']).with_name('entity.bin').read_bytes()==TEXT.encode('utf8')
scan=[]
for i,text in enumerate(['BORG CIPHER','xBorg cipher','Borg_cipher','éBorg cipher🙂','Borg\r\ncipher\n','🙂Borg cipher',('Borg '*64)+'cipher',('Borg '*65)+'cipher','x'*15996+'Borg'+' cipher','Borg '+'x'*15989+'cipher'+'x','Borg '+'x'*15988+' cipher'+'Z','Borg cipher'+'x'*16001]):
 p,_,_=packet(Q+'/scan_'+str(i),dict(text=text))
 if i==7:assert rejects(lambda:PA(p))and rejects(lambda:PB(p));pred='REFUSED'
 else:x,y=PA(p),PB(p);assert x==y;pred=x['prediction_pass'];assert x['window']==text[:16000]and pred is [True,False,False,True,True,True,True,None,False,False,False,False][i]
 scan.append(dict(case=i,primary=pred))
bad=[];original=io.read(packets['positive'])
for i,(key,value)in enumerate([('url','https://wrong.invalid/'),('logical_open_calls',True),('creator_pid',0),('complete_entity_bytes',True),('complete_entity_SHA256','0'*64),('finished_utc','1900-01-01T00:00:00+00:00'),('read_call_returned_bytes',0),('source_status','UNREGISTERED')]):
 folder=Q+'/bad_'+str(i);io.local(folder).mkdir();root=io.local(packets['positive']).parent
 for f in root.iterdir():
  if f.name!='packet.json':io.local(folder+'/'+f.name).open('xb').write(f.read_bytes())
 v=copy.deepcopy(original);v[key]=value;p=folder+'/packet.json';io.write(p,v);assert rejects(lambda:PA(p))and rejects(lambda:PB(p));bad.append(key)
frames={r:{**PA(packets['positive']),'role':r}for r in ['A','B']};claims=[]
def claim(d,expected):
 ledger=assemble(d,frames,'0'*64);x,y=CA(ledger,frames),CB(ledger,frames);assert x==y and x['secondary_pointer_prediction_pass']is expected;claims.append(dict(case=len(claims),secondary=expected));return ledger
ledger=claim(decisions(),True);claim(decisions(True,False),False);claim(decisions(False,False),None)
for scope in ['RELATED_OTHER_RESOURCE','CURRENT_PAGE_GENERAL','UNRESOLVED']:
 d=decisions();d['claims'][0]['scope']=scope;claim(d,False)
for confidence in ['LOW','MEDIUM']:
 d=decisions();d['claims'][0]['confidence']=confidence;claim(d,False)
d=decisions();d['public_native_text_example_observed']=True;claim(d,None)
invalid=[]
for i,edit in enumerate([lambda x:x['roles']['A']['claims'][0].update(start=True),lambda x:x['roles']['A']['claims'][0].update(end=99999),lambda x:x['roles']['A']['claims'][0].update(confidence='CERTAIN'),lambda x:x['roles']['A']['claims'][0].update(scope='UNKNOWN'),lambda x:x['roles']['A']['claims'][0].update(interpretation='\ud800'),lambda x:x.update(extra=1),lambda x:x['roles']['A'].update(source_window_SHA256='f'*64),lambda x:x['roles']['A']['claims'].append(copy.deepcopy(x['roles']['A']['claims'][0]))]):
 z=copy.deepcopy(ledger);edit(z);assert rejects(lambda:CA(z,frames))and rejects(lambda:CB(z,frames));invalid.append(i)
# Odd total25 allowed,26 refused, using independently valid unequal note-word spans.
wordtext=' '.join(['w']*13);wf={r:{**frames[r], 'window':wordtext,'window_UTF8_SHA256':hashlib.sha256(wordtext.encode()).hexdigest()}for r in ['A','B']};wl=assemble(decisions(False,False),wf,'0'*64)
for r,n in [('A',12),('B',13)]:
 q=' '.join(['w']*n);wl['roles'][r]['claims']=[dict(field='OTHER',scope='UNRESOLVED',literal=q,start=0,end=len(q),interpretation='Owned words.',confidence='LOW')]
assert CA(wl,wf)==CB(wl,wf)and CA(wl,wf)['global_literal_words']==25
wl['roles']['A']['claims']=copy.deepcopy(wl['roles']['B']['claims']);assert rejects(lambda:CA(wl,wf))and rejects(lambda:CB(wl,wf))
attributes=[]
for q,valid in [('href="a"',True),("SRC = 'a&amp;b'",True),('href=a',False),('href=""',False),('data-href="a"',False),(' href="a"',False),('href="a"x',False),('href="a\nb"',False),('href="a<b"',False),('href="a\x00b"',False)]:
 text='Borg cipher '+q;ff={r:{**frames[r],'window':text,'window_UTF8_SHA256':hashlib.sha256(text.encode()).hexdigest()}for r in ['A','B']};dd=decisions(True,False);dd['claims']=[dict(field='KEY_POINTER',scope='CURRENT_BORG_CONTROL',literal=q,interpretation='Owned syntax control.',confidence='HIGH')];ll=assemble(dd,ff,'0'*64)
 if valid:assert CA(ll,ff)==CB(ll,ff)
 else:assert rejects(lambda:CA(ll,ff))and rejects(lambda:CB(ll,ff))
 attributes.append(dict(valid=valid))
ambiguous=copy.deepcopy(frames);t=TEXT+TEXT
for r in ['A','B']:ambiguous[r].update(window=t,window_UTF8_SHA256=hashlib.sha256(t.encode()).hexdigest())
assert rejects(lambda:assemble(decisions(),ambiguous,'0'*64));dd=decisions()
for c in dd['claims']:c['literal_start']=t.index(c['literal'])
ll=assemble(dd,ambiguous,'0'*64);assert CA(ll,ambiguous)==CB(ll,ambiguous)
strict=[]
for text in ['{"x":1,"x":2}','{"x":NaN}','{"x":Infinity}','{"x":-Infinity}']:assert rejects(lambda:io.decode(text.encode('utf8')));strict.append(True)
assert rejects(lambda:pack([('x',1),('x',2)]))
flows=[]
for name,source,assess,triad,expected in [('positive','positive',True,True,True),('negative','positive',True,False,False),('unassessed','negative',False,False,None),('transport','transport',False,False,None),('decode','decode',False,False,None)]:
 config=Q+'/flow_'+name+'.json';io.write(config,dict(source_path=packets[source]));dest=Q+'/flow_'+name+'_window.json';w=run('window',config,Q+'/flow_'+name+'_actors',dest,True);assert w['window_ready'];static=reading(dest,Q+'/flow_'+name+'_reading',decisions(assess,triad));t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/close_E962_v2.py','--owned-claims',static],Q+'/flow_'+name+'_closure',60);io.write(Q+'/flow_'+name+'_closure_terminal.json',t);assert t['returncode']==0 and t['child_ended'];a=io.read(io.read(static)['dest']);assert a['prediction_pass']is expected and a['P0']=='PASS_SCOPED_PROVENANCE';flows.append(dict(name=name,secondary=expected))
partials=[]
for phase in ['window','claims']:
 for role in ['A','B']:
  for kind in ['failure','missing','deadline']:
   n=phase+'_'+role+'_'+kind;config=Q+'/partial_'+n+'.json'
   if phase=='window':io.write(config,dict(source_path=packets['positive']))
   else:io.write(config,io.read(Q+'/flow_positive_reading/claim_runtime.json'))
   a=run(phase,config,Q+'/partial_'+n+'_actors',Q+'/partial_'+n+'_final.json',True,role,kind);assert a['P0']=='PARTIAL_REQUIRED_'+phase.upper()+'_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partials.append(n)
# Standalone fresh worker, and full malformed-packet refusal write/reread.
cfg=Q+'/standalone.json';io.write(cfg,dict(source_path=packets['positive']));out=Q+'/standalone_actor.json';t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E962_worker.py','window','A',cfg,out],Q+'/standalone',20);io.write(Q+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended']and io.read(out)['status']=='COMPLETE'
cfg=Q+'/malformed_flow.json';io.write(cfg,dict(source_path=Q+'/bad_0/packet.json'));a=run('window',cfg,Q+'/malformed_flow_actors',Q+'/malformed_flow_final.json',True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='NOT_READY_WINDOW_CONTRACT'and not a['window_ready']
io.write(io.BASE+'/qualification.json',dict(status='PASS',header_cases=hc,source_cases=cases,scan_cases=scan,malformed_packets=bad,claim_cases=claims,invalid_claims=invalid,attribute_cases=attributes,ambiguous_spans_refused_explicit_allowed=True,standalone_worker_success=True,full_malformed_refusal_flow=True,quote_25_allowed_26_refused=True,strict_JSON_refusals=strict,duplicate_final_key_refused=True,fresh_full_flows=flows,injected_real_owned_actor_partial_controls=partials,all_owned_children_ended=True,real_network_unqualified_by_owned_stubs=True));print('E962 owned headers/source/windows/claims/full flows and both-position process controls PASS; no network.')
