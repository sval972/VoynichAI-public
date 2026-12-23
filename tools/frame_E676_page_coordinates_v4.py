from pathlib import Path
import sys,unittest,collections
sys.path.insert(0,str(Path.cwd()))
sys.path.insert(0,str(Path('environments/E560_pypdf610').resolve()))
from pypdf import PdfReader
from pypdf.generic import TextStringObject,ByteStringObject
from pypdf._cmap import get_encoding
from src.corpus.pdf_font_resources import FontState,dereference,identity
from src.corpus.pdf_table_locator import IDENTITY,compose,pixel_origin,decode_label
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E676_locator_v4_code_freeze.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_pdf_table_locator.py');assert suite.countTestCases()==17;assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
old=read('results/E676/v1/FRAMING_V3/all_text_show_operations.jsonl.gz');oldby={(r['pdf_page'],r['operation_index']):r for r in old};reader=PdfReader('data/raw/authentic_ciphers/LR080_delivery_v2/paper_2011/hop_0.body');records=[];forms=[]
for number in [3,7]:
    page=reader.pages[number-1];assert list(page.mediabox)==[0,0,612,792] and list(page.cropbox)==[0,0,612,792] and page.rotation==0
    scopes=[dict(resources=page['/Resources'],outer=list(IDENTITY),path=[])];state=FontState();counter=[0];encoding_cache={}
    def before(op,args,cm,tm):
        index=counter[0];counter[0]+=1;state.before(op,args)
        if op==b'Do':
            parent=scopes[-1];ref=parent['resources']['/XObject'].raw_get(args[0]);form=dereference(ref)
            if form.get('/Subtype')!='/Form':raise ValueError('Non-Form Do outside qualified reader')
            matrix=list(map(float,form.get('/Matrix',IDENTITY)));outer=compose(parent['outer'],compose(list(map(float,cm)),matrix));path=parent['path']+[str(args[0])]
            scopes.append(dict(resources=form.get('/Resources',parent['resources']),outer=outer,path=path));forms.append(dict(pdf_page=number,operation_index=index,form_object=identity(ref),resource_path=path,parent_reported_cm=list(map(float,cm)),form_matrix=matrix,page_outer_matrix=outer));return
        if op not in [b'Tj',b'TJ',b"'",b'"']:return
        parent=oldby[number,index];scope=scopes[-1];fonts=scope['resources']['/Font'];fontref=fonts.raw_get(state.font);font=dereference(fontref);fid=identity(fontref);assert fid==parent['font_resolution']['global_font_object']
        if tuple(fid) not in encoding_cache:encoding_cache[tuple(fid)]=get_encoding(font)
        enc,mp=encoding_cache[tuple(fid)];pieces=[]
        for item in parent['pieces']:
            value=dict(item)
            if item['kind']=='STRING':
                try:value['font_decoded_label']=decode_label(bytes.fromhex(item['raw_hex']),enc,mp);value['label_decode_error']=None
                except ValueError as e:value['font_decoded_label']=None;value['label_decode_error']=str(e)
            pieces.append(value)
        values=args[0] if op==b'TJ' else args[-1:];actualraw=[v.original_bytes.hex() for v in values if isinstance(v,(TextStringObject,ByteStringObject))];assert actualraw==[v['raw_hex'] for v in pieces if v['kind']=='STRING']
        records.append(dict(**{k:v for k,v in parent.items() if k!='pieces'},pieces=pieces,resource_path=scope['path'],page_outer_matrix=scope['outer'],page_origin_pixel=pixel_origin(scope['outer'],list(map(float,cm)),list(map(float,tm))),coordinate_policy='Actual enclosing Form transforms composed with parser-local cm; raw text-show origin, no inferred glyph segmentation'))
    def after(op,args,cm,tm):
        state.after(op)
        if op==b'Do':scopes.pop()
    page.extract_text(visitor_operand_before=before,visitor_operand_after=after)
    assert len(scopes)==1 and not state.stack
assert len(records)==len(old)==979 and len(forms)==2
out=Path('results/E676/v1/FRAMING_V4');out.mkdir(exist_ok=False);savegz(out/'all_page_located_operations.jsonl.gz',records);dump(out/'form_transforms.json',forms);dump(out/'summary.json',dict(all_complete=True,fixtures=17,operations=len(records),forms=len(forms),raw_bytes_and_font_identities_equal_v3=True,parent_offsets_preserved=True,source_answer_not_read=True));print(dict(operations=len(records),forms=forms))
