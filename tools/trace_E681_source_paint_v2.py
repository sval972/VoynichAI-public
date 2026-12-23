from pathlib import Path
from io import BytesIO
from copy import deepcopy
import sys,collections
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str(Path('environments/E560_pypdf610').resolve()))
from pypdf import PdfReader
from pypdf.generic import ContentStream,TextStringObject,ByteStringObject
from pypdf._codecs import charset_encoding
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from src.corpus.pdf_paint_state import PaintState,multiply,transform_box,intersect,classify_nonpaint,font_glyph_page_box
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','source_code_freeze','source_code_v2_freeze']:verify_bindings(load('data/metadata/E681_'+n+'.json')['bindings'])
for path,h in load('data/metadata/E681_source_code_freeze.json')['external_runtime_bindings'].items():assert sha(path)==h
check_guard('E681_CONSERVATIVE_PAINT_QUALIFICATION');assert not Path('cache/E681_STOP_AFTER_CURRENT_PAGE').exists();r=PdfReader('data/raw/authentic_ciphers/LR080_delivery_v2/paper_2011/hop_0.body');page=r.pages[6];assert list(page.cropbox)==[0,0,612,792] and page.rotation==0;old={o['operation_index']:o for o in read('results/E676/v1/FRAMING_V4/all_page_located_operations.jsonl.gz') if o['pdf_page']==7};labelrefs=collections.defaultdict(list)
for cell in read('results/E676/v1/ASSOCIATION_V2/all_table_cells.jsonl.gz'):
    if cell['pdf_page']==7 and cell['column']==0:
        for ref in cell['operator_references']:labelrefs[ref['operation_index']].append(cell['cell_id'])
out=Path('results/E681/v1/SOURCE_V2');out.mkdir(exist_ok=False);font=r.get_object(20);descriptor=font['/FontDescriptor'];fontqual=False;glyph_bounds=None;glyphname=None;gids=[];tt=None;font_em=None;selector=charset_encoding['/WinAnsiEncoding'][0x7c];fm=dict(global_font_object=[20,0],subtype=str(font['/Subtype']),encoding=str(font.get('/Encoding')),descriptor_keys=sorted(map(str,descriptor.keys())),fontfile_object=None,fontfile_path=None,fontfile_sha256=None,fontfile_bytes=None,font_program_status='NO_EMBEDDED_FONTFILE2',not_plaintext_or_glyph_name_inference=True)
if '/FontFile2' in descriptor:
    fontref=descriptor.raw_get('/FontFile2');fontbytes=fontref.get_object().get_data();fontfile=out/'font_20.ttf';fontfile.write_bytes(fontbytes);tt=TTFont(BytesIO(fontbytes),lazy=False,recalcBBoxes=False,recalcTimestamp=False);font_em=tt['head'].unitsPerEm;gs=tt.getGlyphSet();maps=[t for t in tt['cmap'].tables if (t.platformID,t.platEncID)==(3,1)];gids=[tt.getGlyphID(t.cmap[ord(selector)]) for t in maps if ord(selector) in t.cmap];fontqual=font['/Subtype']=='/TrueType' and font['/Encoding']=='/WinAnsiEncoding' and len(gids)==len(maps)>0 and len(set(gids))==1 and gids[0]>0
    if fontqual:
        glyphname=tt.getGlyphName(gids[0]);pen=BoundsPen(gs);gs[glyphname].draw(pen);glyph_bounds=None if pen.bounds is None else list(pen.bounds)
    fm.update(fontfile_object=[fontref.idnum,fontref.generation],fontfile_path=fontfile.as_posix(),fontfile_sha256=sha(fontfile),fontfile_bytes=len(fontbytes),font_program_status='EMBEDDED_FONTFILE2')
fm.update(font_mapping_qualified=fontqual,selector_unicode=ord(selector),candidate_glyph_ids=gids,glyph_name=glyphname,glyph_bounds=glyph_bounds,units_per_em=font_em);dump(out/'bar_font_metadata.json',fm);records=[];forms=[];counter=[0]
def trace(stream,resources,paint,path):
    for args,op in ContentStream(stream,r).operations:
        index=counter[0];counter[0]+=1
        if op==b'Do':
            ref=resources['/XObject'].raw_get(args[0]);form=ref.get_object()
            if form['/Subtype']=='/Form':
                child=PaintState(paint.state);child.state['cm']=multiply(paint.state['cm'],list(map(float,form.get('/Matrix',[1,0,0,1,0,0]))));bbox=transform_box(list(map(float,form['/BBox'])),child.state['cm']);child.state['clip_enclosing_box']=intersect(child.state['clip_enclosing_box'],bbox);forms.append(dict(operation_index=index,path=path+[str(args[0])],form_object=[ref.idnum,ref.generation],enclosing_form_bbox=bbox));trace(form,form.get('/Resources',resources),child,path+[str(args[0])])
            continue
        if op==b'gs':
            ext=resources['/ExtGState'][args[0]];paint.extgstate(ext);continue
        if op in [b'Tj',b'TJ',b"'",b'"']:
            source=old[index];values=args[0] if op==b'TJ' else args[-1:];raws=[v.original_bytes for v in values if isinstance(v,(TextStringObject,ByteStringObject))];assert [v.hex() for v in raws]==[p['raw_hex'] for p in source['pieces'] if p['kind']=='STRING'];assert source['operator']==op.decode('ascii');state=deepcopy(paint.state);assert state['font_resource']==source['font_resource'] and state['font_size']==source['font_size'];world=multiply(source['page_outer_matrix'],source['reported_cm']);assert all(abs(a-b)<1e-8 for a,b in zip(world,state['cm']));box=None;geometryqual=False;leading_adjustment=False
            for value in values:
                if isinstance(value,(TextStringObject,ByteStringObject)):break
                if float(value)!=0:leading_adjustment=True
            isbar=source['font_resolution']['global_font_object']==[20,0] and raws==[b'|']
            if isbar and fontqual and glyph_bounds is not None and op in [b'Tj',b'TJ'] and not leading_adjustment:
                box=font_glyph_page_box(glyph_bounds,font_em,state,source['reported_tm']);geometryqual=state['font_geometry_qualified']
            records.append(dict(pdf_page=7,operation_index=index,resource_path=path,original_operator=source,paint_state=state,label_cell_ids=labelrefs.get(index,[]),is_font20_single_bar=isbar,glyph_page_box=box,glyph_geometry_qualified=geometryqual,classification=classify_nonpaint(state,box,geometryqual)));paint.note_text()
        else:paint.step(op,args)
    assert not paint.stack
trace(page.get_contents(),page['/Resources'],PaintState(),[]);
if tt is not None:tt.close()
assert len(records)==len(old) and {x['operation_index'] for x in records}==set(old);assert {x['operation_index'] for x in records if x['label_cell_ids']}==set(labelrefs);savegz(out/'all_page7_text_paint_states.jsonl.gz',records);dump(out/'form_enclosures.json',forms);bars=[x for x in records if x['is_font20_single_bar'] and x['label_cell_ids']];dump(out/'all_label_bar_observations.json',bars);dump(out/'summary.json',dict(all_complete=True,page7_text_operations=len(records),label_operations=sum(bool(x['label_cell_ids']) for x in records),bar_operations=len(bars),bar_classifications=dict(collections.Counter(x['classification'] for x in bars)),all_label_rows_retained=True,no_answers_new_images_or_key_changes=True));print(dict(operations=len(records),label_operations=sum(bool(x['label_cell_ids']) for x in records),bars=[dict(operation=x['operation_index'],cells=x['label_cell_ids'],classification=x['classification'],mode=x['paint_state']['text_render_mode'],fill=x['paint_state']['fill'],bbox=x['glyph_page_box'],clip=x['paint_state']['clip_enclosing_box']) for x in bars]))
