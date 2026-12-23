"""Independent raw-stream/font/affine replay and full table evidence audit.

Does not import the producer locator, table associator or supplied-table join.
External PDF parsing library is shared and explicitly disclosed.
"""
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
import sys,collections
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str(Path('environments/E560_pypdf610').resolve()))
from pypdf import PdfReader
from pypdf.generic import ContentStream,TextStringObject,ByteStringObject
from pypdf._cmap import get_encoding
from tools.run_positional_inventory import load,dump,sha
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','recursive_v3_output_freeze','geometry_output_freeze','cell_annotations_freeze','association_output_freeze','locator_v4_code_freeze','locator_v4_output_freeze','association_v2_code_freeze','association_v2_output_freeze','fixed_crops_freeze','audit_code_freeze','audit_v2_code_freeze']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
for tag in ['E676_DOCUMENTARY_TABLE_FRAMING_V2','E676_RECURSIVE_FONT_FRAMING_V3','E676_SOURCE_TABLE_GEOMETRY','E676_PUBLISHED_TABLE_CELL_ASSOCIATION','E676_PAGE_COORDINATES_V4','E676_CELL_ASSOCIATION_V2','E676_FIXED_DOCUMENTARY_CROPS']:check_guard(tag)
r=PdfReader('data/raw/authentic_ciphers/LR080_delivery_v2/paper_2011/hop_0.body');ops=read('results/E676/v1/FRAMING_V4/all_page_located_operations.jsonl.gz');by={(x['pdf_page'],x['operation_index']):x for x in ops};streams=[];seen=[]
def mul(left,right):
    return [left[0]*right[0]+left[2]*right[1],left[1]*right[0]+left[3]*right[1],left[0]*right[2]+left[2]*right[3],left[1]*right[2]+left[3]*right[3],left[0]*right[4]+left[2]*right[5]+left[4],left[1]*right[4]+left[3]*right[5]+left[5]]
def close(x,y):assert len(x)==len(y) and all(abs(a-b)<1e-7 for a,b in zip(x,y)),(x,y)
unit=[1.,0.,0.,1.,0.,0.]
for number in [3,7]:
    counter=[0]
    def visit(stream,resources,outer,path,initial_font=None,initial_size=None):
        cs=ContentStream(stream,r);streams.append(dict(pdf_page=number,path=path,decoded_stream_sha256=sha256(cs.get_data()).hexdigest(),operations=len(cs.operations)))
        cm=unit[:];tm=unit[:];tlm=unit[:];font=initial_font;size=initial_size;leading=0.;stack=[]
        for args,op in cs.operations:
            index=counter[0];counter[0]+=1
            if op==b'cm':cm=mul(cm,list(map(float,args)))
            elif op==b'q':stack.append((cm[:],font,size,leading))
            elif op==b'Q':cm,font,size,leading=stack.pop()
            elif op==b'Tf':font=str(args[0]);size=float(args[1])
            elif op==b'BT':tm=unit[:];tlm=unit[:]
            elif op==b'Tm':tm=list(map(float,args));tlm=tm[:]
            elif op in [b'Td',b'TD']:
                tx,ty=map(float,args)
                if op==b'TD':leading=-ty
                tlm=mul(tlm,[1,0,0,1,tx,ty]);tm=tlm[:]
            elif op==b'TL':leading=float(args[0])
            elif op==b'T*':tlm=mul(tlm,[1,0,0,1,0,-leading]);tm=tlm[:]
            elif op==b'Do':
                form=resources['/XObject'][args[0]];assert form['/Subtype']=='/Form'
                fm=list(map(float,form.get('/Matrix',unit)));visit(form,form.get('/Resources',resources),mul(outer,mul(cm,fm)),path+[str(args[0])],font,size)
            elif op in [b'Tj',b'TJ',b"'",b'"']:
                assert op in [b'Tj',b'TJ'],'Quote text positioning not qualified in this audit'
                saved=by[number,index];assert saved['resource_path']==path and saved['font_resource']==font and saved['font_size']==size
                ref=resources['/Font'].raw_get(font);assert saved['font_resolution']['global_font_object']==[ref.idnum,ref.generation]
                values=args[0] if op==b'TJ' else args[-1:];raws=[x.original_bytes for x in values if isinstance(x,(TextStringObject,ByteStringObject))];assert [x.hex() for x in raws]==[p['raw_hex'] for p in saved['pieces'] if p['kind']=='STRING']
                close(saved['reported_cm'],cm);close(saved['reported_tm'],tm);close(saved['page_outer_matrix'],outer)
                world=mul(outer,cm);x=world[0]*tm[4]+world[2]*tm[5]+world[4];y=world[1]*tm[4]+world[3]*tm[5]+world[5];close(saved['page_origin_pixel'],[x/72*160,(792-y)/72*160])
                # Labels use independently assembled font mappings, never str(PDFstring).
                enc,mp=get_encoding(ref.get_object())
                for raw,p in zip(raws,[p for p in saved['pieces'] if p['kind']=='STRING']):
                    if p['font_decoded_label'] is None:continue
                    if isinstance(enc,dict):text=''.join(mp.get(enc[b],enc[b]) for b in raw)
                    elif enc=='utf-16-be':text=''.join(mp[chr(int.from_bytes(raw[k:k+2],'big'))] for k in range(0,len(raw),2))
                    else:raise AssertionError('Unexpected certified encoding')
                    assert text==p['font_decoded_label']
                seen.append((number,index))
        assert not stack
    visit(r.pages[number-1].get_contents(),r.pages[number-1]['/Resources'],unit[:],[])
assert len(seen)==len(set(seen))==len(ops)==979
a=load('data/metadata/E676_table_cell_annotations.json');geometry={g['pdf_page']:g['geometry'] for g in load('results/E676/v1/GEOMETRY/observed_table_grid_lines.json')['records']};cells=read('results/E676/v1/ASSOCIATION_V2/all_table_cells.jsonl.gz');cellby={x['cell_id']:x for x in cells};assigned=[];glyph_units=0;label_parts=0
for cell in cells:
    page=cell['pdf_page'];xs=[z['center'] for z in geometry[page]['vertical_lines']];ys=[z['center'] for z in geometry[page]['horizontal_lines']];row=cell['row'];col=cell['column'];assert cell['pixel_bounds']==[xs[col],ys[row],xs[col+1],ys[row+1]]
    refs=[]
    for source in ops:
        if source['pdf_page']!=page:continue
        x,y=source['page_origin_pixel']
        if xs[col]<=x<xs[col+1] and ys[row]<=y<ys[row+1]:refs.append(source)
    assert [(s['pdf_page'],s['operation_index']) for s in refs]==[(z['pdf_page'],z['operation_index']) for z in cell['operator_references']]
    assigned.extend((s['pdf_page'],s['operation_index']) for s in refs)
    parts=[];expected_units=[];expected_layout=[]
    isglyph=col in [0,2,4,6] if page==3 else col==1
    for source in refs:
        font=source['font_resolution']['global_font_object']
        for j,p in enumerate(source['pieces']):
            if p['kind']!='STRING':continue
            raw=bytes.fromhex(p['raw_hex'])
            if isglyph and font in a['glyph_font_objects']:
                key=':'.join(map(str,font));width=a['font_code_unit_bytes'][key];assert len(raw)%width==0
                for st in range(0,len(raw),width):
                    target=expected_layout if raw[st:st+width].hex() in a['layout_code_units_explicit'][key] else expected_units
                    target.append((font,raw[st:st+width].hex(),source['operation_index'],j,st,st+width))
            else:assert p['font_decoded_label'] is not None;parts.append(p['font_decoded_label'])
    assert ''.join(parts).strip()==cell['printed_text']
    for field,expected in [('glyph_candidates',expected_units),('layout_code_units',expected_layout)]:
        actual=[(g['font_object'],g['encoded_hex'],g['source_reference']['operation_index'],g['source_reference']['piece_index'],g['source_reference']['encoded_byte_start'],g['source_reference']['encoded_byte_end']) for g in cell[field]];assert actual==expected
    if cell['other_nonlayout']:
        assert cell['cell_id']=='P7_R00_C1' and cell['printed_text']=='Ciphertext'
        assert all(x['reason']=='FOREIGN_GLYPH_FONT_OR_BYTE_UNKNOWN' for x in cell['other_nonlayout'])
    glyph_units+=len(expected_units);label_parts+=len(parts)
assert len(assigned)==len(set(assigned));outside=[x for x in seen if x not in set(assigned)]
trans=load('results/E676/v1/ASSOCIATION_V2/source_transcription_pairs.json');keyrows=load('results/E676/v1/ASSOCIATION_V2/source_key_rows.json');bridge=load('results/E676/v1/ASSOCIATION_V2/supplied_bridge.json')
assert len(cells)==312 and len(trans)==120 and len(keyrows)==35
lookup=collections.defaultdict(list);unqualified=[]
for row,spec in zip(keyrows,a['key_value_rows']):
    lc=cellby[row['label_cell']];gc=cellby[row['glyph_cell']];assert row['value']==spec and row['observed_label_text']==lc['printed_text'] and row['glyph_candidates']==gc['glyph_candidates'];valid=''.join(lc['printed_text'].split())==''.join(spec['printed'].split());assert valid==row['label_verified']
    if not valid:unqualified.append(row['row']);continue
    for glyph in gc['glyph_candidates']:
        for value in spec['alternatives']:lookup[(tuple(glyph['font_object']),glyph['encoded_hex'])].append((spec['kind'],value,row['row'],glyph['source_reference']))
assert bridge['unqualified_key_rows']==unqualified==[2,17,23]
for pair,entry in zip(trans,bridge['entries']):
    assert pair==entry['source_pair'];gc=cellby[pair['glyph_cell']];cc=cellby[pair['code_cell']];assert gc['glyph_candidates']==pair['glyph_candidates'] and cc['printed_text']==pair['code_label'];assert not pair['uncertified_label_or_glyph']
    if not pair['glyph_candidates']:assert not pair['code_label'] and entry['status']=='EMPTY_TABLE_PAIR';continue
    assert len(pair['glyph_candidates'])==1;g=pair['glyph_candidates'][0];expected=lookup[(tuple(g['font_object']),g['encoded_hex'])]
    actual=[(v['kind'],v['value'],v['key_row'],v['glyph_reference']) for v in entry['supplied_values']];assert actual==expected
    assert entry['status']==('RECONSTRUCTED_SUPPLIED_VALUES' if expected else 'UNMAPPED_PUBLISHED_KEY_GLYPH')
counts=dict(collections.Counter(e['status'] for e in bridge['entries']));assert counts=={'RECONSTRUCTED_SUPPLIED_VALUES':76,'EMPTY_TABLE_PAIR':28,'UNMAPPED_PUBLISHED_KEY_GLYPH':16}
dump(Path('results/E676/v1/independent_audit.json'),dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),raw_operations=979,decoded_source_streams=streams,table_cells=312,source_pairs=120,key_rows=35,glyph_units=glyph_units,label_parts=label_parts,assigned_operations=len(assigned),outside_table_operations=len(outside),statuses=counts,unqualified_key_rows=unqualified,shared_external_pypdf_parser_and_cmap_disclosed=True,no_producer_locator_or_join_imported=True,no_answer_or_decoder_run=True));print(dict(all_complete=True,statuses=counts,unqualified_rows=unqualified))
