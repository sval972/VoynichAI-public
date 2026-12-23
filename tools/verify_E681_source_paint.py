"""Independent raw PDF graphics-state and source-free certificate replay."""
from pathlib import Path
from copy import deepcopy
from datetime import datetime,timezone
import sys,collections
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str(Path('environments/E560_pypdf610').resolve()))
from pypdf import PdfReader
from pypdf.generic import ContentStream,TextStringObject,ByteStringObject
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','source_code_freeze','source_code_v2_freeze','source_output_v2_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E681_'+n+'.json')['bindings'])
for tag in ['E681_CONSERVATIVE_PAINT_QUALIFICATION','E681_SOURCE_PAINT_STATE_TRACE_V2']:check_guard(tag)
def certificate(s,box,qualified):
    m=s['text_render_mode']
    if m in [3,7]:return 'CERTIFIED_NONPAINTING_TEXT_MODE'
    a=[s['fill_alpha']] if m in [0,4] else [s['stroke_alpha']] if m in [1,5] else [s['fill_alpha'],s['stroke_alpha']] if m in [2,6] else []
    if a and s['transparency_qualified'] and all(v==0 for v in a):return 'CERTIFIED_ZERO_PAINT_OPACITY'
    outside=box is not None and (box[0]>=box[2] or box[1]>=box[3] or s['clip_enclosing_box'][0]>=s['clip_enclosing_box'][2] or s['clip_enclosing_box'][1]>=s['clip_enclosing_box'][3] or box[2]<=s['clip_enclosing_box'][0] or s['clip_enclosing_box'][2]<=box[0] or box[3]<=s['clip_enclosing_box'][1] or s['clip_enclosing_box'][3]<=box[1])
    if m in [0,4] and qualified and s['font_geometry_qualified'] and outside:return 'CERTIFIED_GLYPH_OUTSIDE_ENCLOSING_CLIP'
    return 'POSSIBLY_PAINTED_OR_UNQUALIFIED'
q=read('results/E681/v1/QUALIFICATION/all_cases.jsonl.gz');assert len(q)==2048
for c in q:
    assert certificate(c['state'],c['glyph_box'],c['glyph_geometry_qualified'])==c['result'];s=c['font_state'];tm=c['text_matrix'];points=[(s['cm'][0]*(s['horizontal_scale']*x+tm[4])+s['cm'][4],s['cm'][3]*(y+s['text_rise']+tm[5])+s['cm'][5]) for x in [-2,5] for y in [-3,7]];assert c['page_bbox']==[min(x for x,y in points),min(y for x,y in points),max(x for x,y in points),max(y for x,y in points)]
def mul(a,b):return [a[0]*b[0]+a[2]*b[1],a[1]*b[0]+a[3]*b[1],a[0]*b[2]+a[2]*b[3],a[1]*b[2]+a[3]*b[3],a[0]*b[4]+a[2]*b[5]+a[4],a[1]*b[4]+a[3]*b[5]+a[5]]
def box_at(b,m):
    ps=[(m[0]*x+m[2]*y+m[4],m[1]*x+m[3]*y+m[5]) for x in [b[0],b[2]] for y in [b[1],b[3]]];return [min(x for x,y in ps),min(y for x,y in ps),max(x for x,y in ps),max(y for x,y in ps)]
def cut(a,b):
    r=[max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])];return [0.,0.,0.,0.] if r[0]>=r[2] or r[1]>=r[3] else r
saved=read('results/E681/v1/SOURCE_V2/all_page7_text_paint_states.jsonl.gz');by={r['operation_index']:r for r in saved};old={r['operation_index']:r for r in read('results/E676/v1/FRAMING_V4/all_page_located_operations.jsonl.gz') if r['pdf_page']==7};assert len(by)==len(saved)==len(old)==411;r=PdfReader('data/raw/authentic_ciphers/LR080_delivery_v2/paper_2011/hop_0.body');page=r.pages[6];font=r.get_object(20);fm=load('results/E681/v1/SOURCE_V2/bar_font_metadata.json');assert '/FontFile2' not in font['/FontDescriptor'] and fm['font_program_status']=='NO_EMBEDDED_FONTFILE2' and fm['fontfile_path'] is None and fm['glyph_bounds'] is None and not fm['font_mapping_qualified'];assert fm['descriptor_keys']==sorted(map(str,font['/FontDescriptor'].keys()));labelrefs=collections.defaultdict(list)
for cell in read('results/E676/v1/ASSOCIATION_V2/all_table_cells.jsonl.gz'):
    if cell['pdf_page']==7 and cell['column']==0:
        for ref in cell['operator_references']:labelrefs[ref['operation_index']].append(cell['cell_id'])
initial=dict(cm=[1.,0.,0.,1.,0.,0.],clip_enclosing_box=[0.,0.,612.,792.],clip_uncertainties=[],fill=['GRAY',[0.]],stroke=['GRAY',[0.]],fill_alpha=1.,stroke_alpha=1.,blend='Normal',softmask='None',transparency_qualified=True,text_render_mode=0,font_resource=None,font_size=0.,horizontal_scale=1.,text_rise=0.,font_geometry_qualified=True);counter=[0];seen=[]
def replay(stream,resources,state,path):
    stack=[];rects=[];unknown=False;clipwait=False;textclip=False
    for args,op in ContentStream(stream,r).operations:
        index=counter[0];counter[0]+=1
        if op==b'q':stack.append(deepcopy(state))
        elif op==b'Q':state=stack.pop()
        elif op==b'cm':state['cm']=mul(state['cm'],list(map(float,args)))
        elif op==b'Do':
            form=resources['/XObject'][args[0]]
            if form['/Subtype']=='/Form':child=deepcopy(state);child['cm']=mul(state['cm'],list(map(float,form.get('/Matrix',[1,0,0,1,0,0]))));child['clip_enclosing_box']=cut(child['clip_enclosing_box'],box_at(list(map(float,form['/BBox'])),child['cm']));replay(form,form.get('/Resources',resources),child,path+[str(args[0])])
        elif op==b'gs':
            ext=resources['/ExtGState'][args[0]]
            if '/ca' in ext:state['fill_alpha']=float(ext['/ca'])
            if '/CA' in ext:state['stroke_alpha']=float(ext['/CA'])
            if '/BM' in ext:state['blend']=str(ext['/BM']).lstrip('/')
            if '/SMask' in ext:state['softmask']=str(ext['/SMask'])
            state['transparency_qualified']=state['blend']=='Normal' and state['softmask'] in ['None','/None']
            if '/Font' in ext:state['font_geometry_qualified']=False
        elif op==b'Tf':state['font_resource']=str(args[0]);state['font_size']=float(args[1]);state['font_geometry_qualified']=True
        elif op==b'Tz':state['horizontal_scale']=float(args[0])/100
        elif op==b'Ts':state['text_rise']=float(args[0])
        elif op==b'Tr':state['text_render_mode']=int(args[0])
        elif op in [b'g',b'G',b'rg',b'RG',b'k',b'K']:
            name='fill' if op in [b'g',b'rg',b'k'] else 'stroke';space='GRAY' if op.lower()==b'g' else 'RGB' if op.lower()==b'rg' else 'CMYK';state[name]=[space,list(map(float,args))]
        elif op in [b'cs',b'CS',b'sc',b'SC',b'scn',b'SCN']:state['fill' if op in [b'cs',b'sc',b'scn'] else 'stroke']=['UNQUALIFIED_COLORSPACE',[str(a) for a in args]]
        elif op==b're':
            x,y,w,h=map(float,args);rects.append(box_at([x,y,x+w,y+h],state['cm']))
        elif op in [b'm',b'l',b'c',b'v',b'y',b'h']:unknown=True
        elif op in [b'W',b'W*']:clipwait=True
        elif op in [b'n',b'S',b's',b'f',b'F',b'f*',b'B',b'B*',b'b',b'b*']:
            if clipwait:
                if unknown:state['clip_uncertainties'].append('UNSUPPORTED_PATH_KEPT_PRIOR_ENCLOSURE')
                elif not rects:state['clip_enclosing_box']=[0.,0.,0.,0.]
                else:state['clip_enclosing_box']=cut(state['clip_enclosing_box'],[min(b[0] for b in rects),min(b[1] for b in rects),max(b[2] for b in rects),max(b[3] for b in rects)])
            rects=[];unknown=False;clipwait=False
        elif op==b'ET' and textclip:state['clip_uncertainties'].append('GLYPH_CLIP_KEPT_PRIOR_ENCLOSURE');textclip=False
        elif op in [b'Tj',b'TJ',b"'",b'"']:
            record=by[index];assert record['original_operator']==old[index] and record['paint_state']==state and record['resource_path']==path and record['label_cell_ids']==labelrefs.get(index,[]);values=args[0] if op==b'TJ' else args[-1:];raws=[v.original_bytes for v in values if isinstance(v,(TextStringObject,ByteStringObject))];assert [v.hex() for v in raws]==[v['raw_hex'] for v in old[index]['pieces'] if v['kind']=='STRING'];assert record['glyph_page_box'] is None and not record['glyph_geometry_qualified'];assert record['is_font20_single_bar']==(old[index]['font_resolution']['global_font_object']==[20,0] and raws==[b'|']);assert certificate(state,None,False)==record['classification'];seen.append(index)
            if state['text_render_mode'] in [4,5,6,7]:textclip=True
    assert not stack
replay(page.get_contents(),page['/Resources'],initial,[]);assert set(seen)==set(old) and len(seen)==411;bars=[x for x in saved if x['is_font20_single_bar'] and x['label_cell_ids']];assert bars==load('results/E681/v1/SOURCE_V2/all_label_bar_observations.json') and len(bars)==3
for bar in bars:assert bar['paint_state']['fill']==['GRAY',[1.]] and bar['paint_state']['text_render_mode']==0 and bar['classification']=='POSSIBLY_PAINTED_OR_UNQUALIFIED'
assert sum(bool(x['label_cell_ids']) for x in saved)==78;dump(Path('results/E681/v1/independent_audit.json'),dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),qualification_cases=2048,page_text_operations=411,label_operations=78,label_bars=3,bar_fill='WHITE_GRAY1',bar_no_paint_certificates=0,source_font20_unembedded=True,glyph_bounds_withheld=True,no_producer_state_or_classifier_imports=True,external_pypdf_parser_shared=True,no_answers_images_or_key_changes=True));print(dict(all_complete=True,operations=411,labelops=78,bars=3,no_paint_certificates=0))
