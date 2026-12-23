from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E942_driver.py').read_text().replace('E942','E951')
s=s.replace('from tools.E951_text_B import derive as B','from tools.E951_text_B import derive as B\nfrom tools.E951_outline_A import project as OA\nfrom tools.E951_outline_B import project as OB')
s=s.replace(" and v['physical_pages']==[1]",'')
a=s.index("   if v['status']=='COMPLETE':");b=s.index('   values.append(v)',a)
s=s[:a]+'''   if v['status']=='COMPLETE':
    count=v['page_count'];assert type(count)is int and 1<=count<=6 and v['physical_pages']==list(range(1,count+1))and len(v['retained_page_texts'])==count
    texts=[]
    for i,row in enumerate(v['retained_page_texts'],1):
     assert row['PDF_page']==i and row['path']==folder+'/text/p'+str(i)+'.txt'and io.sha(row['path'])==row['sha256']
     text=io.local(row['path']).read_bytes().decode('utf8','strict');assert len(text)==row['scalars'];texts.append(text)
    r=io.read(io.REG);expected=dict(identity=(A if role=='A'else B)(texts[0],r['target_title'],r['target_author_literals']),outline=(OA if role=='A'else OB)(texts))
    assert v['result']==expected
'''+s[b:]
a=s.index("    left={k:x[k]for k in ['page_count','encrypted']}");b=s.index('\n assert (io.sha(raw)',a)
s=s[:a]+'''    left={k:x[k]for k in ['page_count','encrypted']};right={k:y[k]for k in left};ix=x['result']['identity'];iy=y['result']['identity'];ox=x['result']['outline'];oy=y['result']['outline']
    fields=['comparable_keys','candidate_indices','selected_key','selected_occurrence_index','prediction_pass','P1']
    if left!=right or ix['ready']!=iy['ready']or ix['features']!=iy['features']or any(ox[k]!=oy[k]for k in fields):P0='NOT_READY_TECHNICAL_GATE';P1='EXTRACTOR_DISAGREEMENT'
    else:
     metadata=dict(page_count=x['page_count'],encrypted=x['encrypted'],extractor_versions=[dict(role=v['role'],**v['result'])for v in values],selected_outline_key=ox['selected_key'],shared_document_not_independent_historical_authentication=True)
     if not ix['ready']:P1='NOT_READY_TEXT_PREFIX'
     else:
      pred=ix['features']['prediction_pass']and ox['prediction_pass'];P1='SCOPED_IDENTITY_AND_OUTLINE_POINTER_ONLY'if pred else'ASSESSED_LITERAL_OR_HEADING_PREDICTION_FALSE'
'''+s[b:]
s=s.replace("if __name__=='__main__':actual()", "if __name__=='__main__':\n if len(sys.argv)==1:actual()\n else:run(*sys.argv[1:],synthetic=True)")
s=s.replace('conditional firstpage text audit','conditional identity/outline text audit');ast.parse(s)
(R/'tools/E951_driver.py').open('xb').write(s.encode())
print('E951 composite independent-extractor final writer built; no source request.')
