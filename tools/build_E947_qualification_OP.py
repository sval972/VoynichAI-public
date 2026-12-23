from pathlib import Path
import ast,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
head='''from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E947_io as io
from tools.E947_contract import project as A
from tools.E947_reference import project as B
from tools.E947_driver import run
from tools.E844_io import owned,WORKER,decode
call=io.read('data/metadata/E947_tool_plan.json')['calls'][0]
author='Gasparis Schotti';title='schola steganographica';both=author+' / '+title
base=dict(index=0,call_args=call,started_utc='2026-10-21T00:00:00Z',finished_utc='2026-10-21T00:00:01Z',return_value=both,tool_raised=False);cases=[]
def trial(name,value=None,mut=None,ready=True,coverage=(True,True),pred=True,count=None):
 e=copy.deepcopy(base)
 if value is not None:e['return_value']=value
 if mut:mut(e)
 answers=[]
 for fn in [A,B]:
  try:v=fn(e,call)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):v=None
  assert(v is not None)==ready,name
  if ready:
   assert v['phrase_coverage']==list(coverage)and v['prediction_pass']is pred,name
   if count is not None:assert len(v['literal_occurrences'])==count,name
   for x in v['literal_occurrences']:assert v['window'][x['start']:x['end']]==x['literal'],name
  answers.append(v)
 assert answers[0]==answers[1],name;cases.append(name);return answers[0]
trial('exact',count=2);trial('upper',both.upper());trial('lower',both.lower());trial('mixed','gAsPaRiS sChOtTi / ScHoLa StEgAnOgRaPhIcA')
for name,gap in [('tab','\\t'),('newline','\\n'),('NBSP','\\u00a0'),('EMSPACE','\\u2003'),('control','\\x1c'),('multiple',' \\t\\n')]:trial('whitespace_'+name,both.replace(' ',gap))
trial('reverse',title+' '+author)
trial('punctuation','['+author+'] ('+title+')')
v=trial('duplicates',both+' '+both,count=4);assert [x['phrase_index']for x in v['literal_occurrences']]==[0,1,0,1]
trial('empty','',coverage=(False,False),pred=False,count=0)
trial('error','Internal Error',coverage=(False,False),pred=False)
trial('author_only',author,coverage=(True,False),pred=False)
trial('title_only',title,coverage=(False,True),pred=False)
trial('raised','Owned error',mut=lambda e:e.update(tool_raised=True),coverage=(False,False),pred=None)
trial('blocks',{'content':[{'type':'text','text':author},{'type':'image','text':title},{'type':'text','text':title}]})
trial('ignored_image',{'content':[{'type':'text','text':author},{'type':'image','text':title}]},coverage=(True,False),pred=False)
trial('canonical',{'author':author,'title':title})
for name,value in [('longS',both.replace('schola','ſchola')),('hyphen',both.replace('steganographica','stegano-graphica')),('OCR',both.replace('steganographica','steganographlca')),('alias',both.replace('schola','scholae')),('attached_prefix',both.replace('schola','aschola')),('attached_suffix',both.replace('steganographica','steganographicaa')),('underscore',both.replace('schola','_schola')),('digit',both.replace('schola','9schola')),('missing_gap',both.replace('schola steganographica','scholasteganographica')),('zero_width',both.replace('schola steganographica','schola\\u200bsteganographica'))]:trial(name,value,coverage=(True,False),pred=False)
trial('author_prefix','a'+author+' / '+title,coverage=(False,True),pred=False)
trial('author_suffix',author+'_ / '+title,coverage=(False,True),pred=False)
trial('twenty',(' '+both)*20,count=40)
trial('twentyone',(' '+author)*21,ready=False)
trial('tail_only','x'*8000+' '+both,coverage=(False,False),pred=False)
trial('cutoff',author+' '+'x'*(8000-len(author)-len(title)-2)+' '+title+'more',coverage=(True,False),pred=False)
trial('trueEOF',both)
for name,mut in [('boolindex',lambda e:e.update(index=False)),('index1',lambda e:e.update(index=1)),('wrongcall',lambda e:e.update(call_args={})),('boolflag',lambda e:e.update(tool_raised=1)),('backwards',lambda e:e.update(finished_utc='2026-10-20T00:00:00Z')),('nonUTC',lambda e:e.update(started_utc='2026-10-21T00:00:00+01:00')),('cap',lambda e:e.update(return_value='x'*(2**21))),('surrogate',lambda e:e.update(return_value='\\ud800')),('nonfinite',lambda e:e.update(return_value=float('nan')))]:trial(name,mut=mut,ready=False)
'''
old=(R/'tools/qualify_E946.py').read_text();tail=old[old.index("root=io.BASE+'/qualification/v1'"):].replace('E946','E947').replace('CANDIDATE_LITERAL_URL_ONLY','LITERAL_AUTHOR_TITLE_COVERAGE_ONLY').replace('NO_CANDIDATE_IN_REGISTERED_WINDOW','LITERALS_NOT_BOTH_PRESENT').replace('regex_vs_manual_no_URL_normalization','regex_vs_manual_no_source_normalization').replace('literal/window/fullfinal','phrase/window/fullfinal')
s=head+tail;ast.parse(s);(R/'tools/qualify_E947.py').open('xb').write(s.encode())
write('data/metadata/E947_qualification_lineage.json',dict(utc=now(),old_full_driver_and_process_control_code='tools/qualify_E946.py',old_SHA256=sha('tools/qualify_E946.py'),new_phrase_fixture_expectations=True,source_access=False))
print('E947 explicit phrase fixtures plus unchanged full-driver/process controls created.')
