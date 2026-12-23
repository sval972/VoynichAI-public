"""Additional bound/printed-identity tests, invoked inside source-free driver."""
from pathlib import Path
import copy
from pypdf import PdfWriter
from tools import E839_geometry_v3 as p,E839_reference_v3 as q
from tools.E839_printed_v3 import printed_identity,TITLE,AUTHOR
from tools.E839_printed_reference_v3 import printed_identity as reference
from tools.decide_E839_v3 import decide
def extra(root):
 cases=[]
 for n in [7,8,200,201]:
  w=PdfWriter()
  for _ in range(n):w.add_blank_page(width=100,height=140)
  path=Path(root)/f'count_{n}.pdf'
  with path.open('xb') as f:w.write(f)
  out=[]
  for fn in [p.geometry,q.geometry]:
   try:out.append(fn(path))
   except ValueError:out.append('REJECT')
  assert out[0]==out[1] and (out[0]!='REJECT')==(8<=n<=200);cases.append('page-count-'+str(n))
 base=dict(PDF_page=1,view_status='COMPLETE',visible_literals=[dict(role='TITLE',text=TITLE,confidence='HIGH'),dict(role='AUTHOR',text=AUTHOR,confidence='HIGH')])
 for mode in ['good','layout_case','wrong_title','wrong_author','medium','partial','other_page','missing']:
  obs=[copy.deepcopy(base)]
  if mode=='layout_case':obs[0]['visible_literals'][0]['text']='  '+TITLE.upper().replace(' ','\n')+'  '
  elif mode=='wrong_title':obs[0]['visible_literals'][0]['text']+='x'
  elif mode=='wrong_author':obs[0]['visible_literals'][1]['text']='Other'
  elif mode=='medium':obs[0]['visible_literals'][0]['confidence']='MEDIUM'
  elif mode=='partial':obs[0]['view_status']='PARTIAL'
  elif mode=='other_page':obs[0]['PDF_page']=2
  elif mode=='missing':obs=[]
  a=printed_identity(obs);assert a==reference(obs) and (a['status']=='PRINTED_TITLE_AUTHOR_AGREEMENT_ONLY')==(mode in ['good','layout_case']);cases.append('printed-'+mode)
 fields={k:None for k in ['EVENT_DEFINITION','REFERENCE_DISTRIBUTION','SELECTION_POLICY','ALTERNATIVE_OR_LIMITATION']};a=decide([base],fields,True);assert a['P1']=='METHOD_RECORDS_PARTIAL_OR_UNKNOWN' and a['P2']=='PARTIAL' and a['printed_identity']['status']=='PRINTED_TITLE_AUTHOR_AGREEMENT_ONLY';cases.append('actual-decision-partial')
 return cases
