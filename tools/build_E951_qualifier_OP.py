from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/qualify_E942_v4.py';s=(R/old).read_text().replace('E942','E951').replace("'/qualification/v4'","'/qualification/v1'")
s=s.replace("text.replace('H-DIBCO','HDIBCO')","text.replace('GRPOLY-DB','GRPOLYDB')")
s=s.replace("('positive',True,'FIRST_PAGE_TEXT_LITERAL_COVERAGE_ONLY')","('positive',True,'SCOPED_IDENTITY_AND_OUTLINE_POINTER_ONLY')")
s=s.replace("('negative',False,'NO_FULL_LITERAL_COVERAGE')","('negative',False,'ASSESSED_LITERAL_OR_HEADING_PREDICTION_FALSE')")
s=s.replace("('encrypted',None,'NOT_READY_PDF_SOURCE_CONTRACT')","('encrypted',None,'NOT_READY_PDF_SOURCE_CONTRACT'),('missing_name',False,'ASSESSED_LITERAL_OR_HEADING_PREDICTION_FALSE'),('no_outline',False,'ASSESSED_LITERAL_OR_HEADING_PREDICTION_FALSE'),('one_page',True,'SCOPED_IDENTITY_AND_OUTLINE_POINTER_ONLY'),('seven_pages',None,'NOT_READY_PDF_SOURCE_CONTRACT'),('zero_pages',None,'NOT_READY_PDF_SOURCE_CONTRACT')")
outline=(R/'tools/qualify_E943.py').read_text();outline=outline[outline.index('def case('):outline.index('\nentries=[]')]
outline=outline.replace('case(','outline_case(').replace('for f in [A,B]','for f in [OA,OB]').replace('cases.append(','outlinecases.append(')
outline=outline.replace('DATASET','DATABASE').replace('dataset','database').replace('EVALUATION','ANNOTATION').replace('evaluation','annotation')
outline=outline.replace("('fourpages',['']*4)","('zeropages',[])").replace("('sixpages',['']*6)","('sevenpages',['']*7)")
outline="from tools.E951_outline_A import project as OA\nfrom tools.E951_outline_B import project as OB\noutlinecases=[]\n"+outline+"\noutline_case('onepage',['II. DATABASE'],True)\noutline_case('sixpages_valid',['II. GRPOLY-DB']+['']*5,True)\n"
mark='headercases=[];base=';at=s.index(mark);s=s[:at]+outline+'\n'+s[at:]
s=s.replace("io.write(io.BASE+'/qualification_v4.json',", "io.write(io.BASE+'/qualification.json',")
s=s.replace('pure_text_cases=cases,header_cases=headercases','pure_text_cases=cases,pure_outline_cases=outlinecases,header_cases=headercases')
s=s.replace('all_owned_children_ended=True,network_requests=0','positive_input_root=good[0],positive_input_raw=good[1],all_owned_children_ended=True,network_requests=0')
s=s.replace("print('E951 owned PDF/text/header/capture/fullfinal and both processposition checks PASS; no source.')","print('E951 owned composite identity/outline/header/capture/fullfinal and both processposition checks PASS; no source.')")
ast.parse(s);(R/'tools/qualify_E951.py').open('xb').write(s.encode())
write('data/metadata/E951_qualifier_lineage.json',dict(utc=now(),old_qualifier_hashes={old:sha(old),'tools/qualify_E943.py':sha('tools/qualify_E943.py')},new_composite_whole_final_positive_negative_and_refusal_cases=True,extra_one_six_seven_zero_page_cases=True,request_and_both_PDF_actor_partial_controls_retained=True,no_source_request=True))
print('E951 composite qualifier created with explicit new expectations; no actual PDF processing.')
