from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E945_preregistration.json');old='tools/qualify_E944.py';assert sha(old)==r['bindings'][old];source=(R/old).read_text('utf8');claims=source[source.index('def claim('):source.index('entries=[];positiveconfig=None')];tail=source[source.index('entries=[];positiveconfig=None'):]
prefix=r'''from pathlib import Path
import sys,copy,hashlib,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E945_io as io
from tools.E945_window_A import build as WA
from tools.E945_window_B import build as WB
from tools.E945_claims_A import check as CA
from tools.E945_claims_B import check as CB
from tools.E945_driver import run,unavailable_final,validate_claim_flow
for p in (R/'tools').glob('*E945*.py'):ast.parse(p.read_text('utf8'))
q=io.BASE+'/qualification';io.local(q).mkdir(parents=True,exist_ok=False)
body='Reference ink pixels are labelled.\nTraining data for this release.\nOwned evaluation context.\n'
def fixture(root,bodytext=body):
 io.local(root).mkdir(parents=True,exist_ok=False);sources={};frames={}
 for role in ['A','B']:
  eol='\n'if role=='A'else'\r\n';before='Owned cover text.'+eol;heading='I. INTRODUCTION'+eol;section=bodytext.replace('\n',eol);nexthead='II. METHODS AND PARTICIPANTS'+eol;lo=len(before)+len(heading);hi=lo+len(section);text=before+heading+section+nexthead+'OWNED EXCLUDED PARTICIPANT BODY';p=root+'/'+role+'_page1.txt';raw=text.encode();io.local(p).open('xb').write(raw)
  spec=dict(role=role,source_path=p,source_SHA256=io.sha(p),source_page_text_scalars=len(text),start_after_heading=lo,end_before_next_heading=hi,selected_section_scalars=hi-lo,next_section_boundary=dict(PDF_page=1,Roman='II',start=hi),prior_fullpage_machine_processed_and_DEVELOPMENT_quarantined=True)
  outline=dict(role=role,headings=[dict(PDF_page=1,Roman='I',derived_title='introduction',start=len(before),end=lo,raw_line=heading),dict(PDF_page=1,Roman='II',derived_title='methodsandparticipants',start=hi,end=hi+len(nexthead),raw_line=nexthead)],page_counts=[dict(PDF_page=1,text_scalars=len(text))]);sources[role]=dict(spec=spec,outline=outline);frames[role]=WA(raw,spec,outline);assert frames[role]==WB(raw,spec,outline)
 return sources,frames
sources,frames=fixture(q+'/base');windowcases=[]
def wcase(name,raw,spec,outline,refused=False):
 result=[]
 for f in [WA,WB]:
  try:v=f(raw,spec,outline);status='COMPLETE'
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):v=None;status='REFUSED'
  result.append((status,v))
 assert result[0]==result[1],name;assert(result[0][0]=='REFUSED')is refused,name;windowcases.append(dict(name=name,status=result[0][0]))
base=sources['A'];raw=io.local(base['spec']['source_path']).read_bytes();wcase('positive',raw,base['spec'],base['outline']);b=sources['B'];wcase('CRLF',io.local(b['spec']['source_path']).read_bytes(),b['spec'],b['outline'])
for name,change in [('role',lambda s,o:s.update(role='B')),('hash',lambda s,o:s.update(source_SHA256='0'*64)),('boolstart',lambda s,o:s.update(start_after_heading=True)),('empty',lambda s,o:s.update(start_after_heading=s['end_before_next_heading'])),('count',lambda s,o:s.update(source_page_text_scalars=1)),('size',lambda s,o:s.update(selected_section_scalars=1)),('boundarypage',lambda s,o:s['next_section_boundary'].update(PDF_page=4)),('boolboundary',lambda s,o:s['next_section_boundary'].update(start=False)),('typedpage',lambda s,o:s['next_section_boundary'].update(PDF_page=True)),('Romanboundary',lambda s,o:s['next_section_boundary'].update(Roman='III')),('outsidepath',lambda s,o:s.update(source_path='../x')),('wrongheadingend',lambda s,o:o['headings'][0].update(end=1)),('firstliteral',lambda s,o:o['headings'][0].update(raw_line='Wrong')),('nextliteral',lambda s,o:o['headings'][1].update(raw_line='X'+o['headings'][1]['raw_line'][1:])),('duplicatefirst',lambda s,o:o['headings'].append(copy.deepcopy(o['headings'][0]))),('duplicatenext',lambda s,o:o['headings'].append(copy.deepcopy(o['headings'][1]))),('nextsection',lambda s,o:o['headings'][1].update(start=1)),('boolheading',lambda s,o:o['headings'][0].update(start=False)),('missingnext',lambda s,o:o['headings'].pop()),('EOFoverrun',lambda s,o:s.update(end_before_next_heading=s['source_page_text_scalars'])),('crossnext',lambda s,o:s.update(end_before_next_heading=s['end_before_next_heading']+1,selected_section_scalars=s['selected_section_scalars']+1))]:
 s=copy.deepcopy(base['spec']);o=copy.deepcopy(base['outline']);change(s,o);wcase(name,raw,s,o,True)
for name,b in [('UTF8',b'\xff'),('surrogate',b'\xed\xa0\x80'),('rawcap',b'x'*80001)]:s=copy.deepcopy(base['spec']);s['source_SHA256']=hashlib.sha256(b).hexdigest();wcase(name,b,s,base['outline'],True)
for n,refused in [(4096,False),(4097,True)]:
 first='I. INTRODUCTION\n';section='x'*(n-1)+'\n';following='II. METHODS AND PARTICIPANTS\n';t=first+section+following+'OWNED EXCLUDED';p=q+'/boundary'+str(n)+'.txt';io.local(p).open('xb').write(t.encode());lo=len(first);hi=lo+n;s=copy.deepcopy(base['spec']);s.update(source_path=p,source_SHA256=io.sha(p),source_page_text_scalars=len(t),start_after_heading=lo,end_before_next_heading=hi,selected_section_scalars=n,next_section_boundary=dict(PDF_page=1,Roman='II',start=hi));o=copy.deepcopy(base['outline']);o['headings'][0].update(start=0,end=lo,raw_line=first);o['headings'][1].update(start=hi,end=hi+len(following),raw_line=following);o['page_counts'][0]['text_scalars']=len(t);wcase('slice'+str(n),t.encode(),s,o,refused)
'''
# Preamble is a raw code literal: reduce deliberate double escapes only there.
prefix=prefix.replace('\\\\','\\')
text=prefix+claims+tail.replace('E944','E945');ast.parse(text);(R/'tools/qualify_E945.py').open('x',encoding='utf8',newline='\n').write(text)
write('data/metadata/E945_qualifier_lineage.json',dict(utc=now(),old_qualifier=old,old_qualifier_SHA256=sha(old),new_qualifier_SHA256=sha('tools/qualify_E945.py'),new_withinpage_constructor_cases=True,claim_gate_cases_and_fullflow_controls_reused_unchanged=True,no_actual_source_read=True));print('E945 new withinpage bounds cases plus unchanged claim/fullflow tests prepared; no actualsource.')
