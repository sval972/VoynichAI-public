from pathlib import Path
import sys,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.published_table_bridge import join_supplied_tables
for n in ['preregistration','recursive_v3_output_freeze','geometry_output_freeze','cell_annotations_freeze','association_code_freeze','association_v2_code_freeze']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_published_table_bridge.py');assert suite.countTestCases()==12;tr=unittest.TextTestRunner(verbosity=2).run(suite);assert tr.wasSuccessful();out=Path('results/E676/v1/ASSOCIATION_V2');out.mkdir(exist_ok=False);a=load('data/metadata/E676_table_cell_annotations.json');geoms={r['pdf_page']:r['geometry'] for r in load('results/E676/v1/GEOMETRY/observed_table_grid_lines.json')['records']};cells={}
for page,g in geoms.items():
    xs=[x['center'] for x in g['vertical_lines']];ys=[y['center'] for y in g['horizontal_lines']];spec=a['figure2' if page==3 else 'figure6'];assert len(xs)-1==spec['columns'] and len(ys)-1==spec['rows']
    for row in range(len(ys)-1):
        for col in range(len(xs)-1):cells[page,row,col]=dict(cell_id=f'P{page}_R{row:02}_C{col}',pdf_page=page,row=row,column=col,pixel_bounds=[xs[col],ys[row],xs[col+1],ys[row+1]],operator_references=[],printed_text_parts=[],glyph_candidates=[],layout_code_units=[],other_nonlayout=[])
for op in read('results/E676/v1/FRAMING_V4/all_page_located_operations.jsonl.gz'):
    page=op['pdf_page'];x,y=op['page_origin_pixel'];g=geoms[page];xs=[z['center'] for z in g['vertical_lines']];ys=[z['center'] for z in g['horizontal_lines']];col=next((i for i in range(len(xs)-1) if xs[i]<=x<xs[i+1]),None);row=next((i for i in range(len(ys)-1) if ys[i]<=y<ys[i+1]),None)
    if col is None or row is None:continue
    cell=cells[page,row,col];font=op['font_resolution']['global_font_object'];isglyph=(page==3 and col in a['figure2']['glyph_columns']) or (page==7 and col==1);cell['operator_references'].append(dict(pdf_page=page,operation_index=op['operation_index'],origin_pixel=[x,y],font_object=font))
    for j,piece in enumerate(op['pieces']):
        if piece['kind']!='STRING':continue
        ref=dict(pdf_page=page,operation_index=op['operation_index'],piece_index=j);raw=bytes.fromhex(piece['raw_hex']) if piece['raw_hex'] is not None else None
        if isglyph and font in a['glyph_font_objects'] and raw is not None:
            key=':'.join(map(str,font));width=a['font_code_unit_bytes'][key]
            if len(raw)%width:cell['other_nonlayout'].append(dict(source_reference=ref,reason='INCOMPLETE_ENCODED_UNIT',raw_hex=piece['raw_hex']));continue
            for start in range(0,len(raw),width):
                code=raw[start:start+width].hex();item=dict(font_object=font,encoded_hex=code,source_reference=dict(**ref,encoded_byte_start=start,encoded_byte_end=start+width))
                if code in a['layout_code_units_explicit'][key]:cell['layout_code_units'].append(item)
                else:cell['glyph_candidates'].append(item)
        else:
            text=piece['font_decoded_label'];
            if text is None:
                cell['other_nonlayout'].append(dict(source_reference=ref,reason='UNKNOWN_FONT_LABEL_ENCODING',raw_hex=piece['raw_hex']));continue
            cell['printed_text_parts'].append(dict(source_reference=ref,font_object=font,text=text))
            if text.strip() and isglyph and not (page==7 and text.strip()=='*'):cell['other_nonlayout'].append(dict(source_reference=ref,reason='FOREIGN_GLYPH_FONT_OR_BYTE_UNKNOWN',text=text,font_object=font))
            if text.strip() and page==3 and not isglyph and font not in a['code_font_objects']:cell['other_nonlayout'].append(dict(source_reference=ref,reason='FOREIGN_CODE_LABEL_FONT',text=text,font_object=font))
for cell in cells.values():cell['printed_text']=''.join(p['text'] for p in cell['printed_text_parts']).strip()
savegz(out/'all_table_cells.jsonl.gz',[cells[k] for k in sorted(cells)])
trans=[]
for row in range(30):
    for col in a['figure2']['glyph_columns']:
        glyph=cells[3,row,col];code=cells[3,row,col+1];trans.append(dict(pair_id=f'T_R{row:02}_C{col}',glyph_cell=glyph['cell_id'],code_cell=code['cell_id'],code_label=code['printed_text'],glyph_candidates=glyph['glyph_candidates'],uncertified_label_or_glyph=bool(glyph['other_nonlayout'] or code['other_nonlayout'])))
keyrows=[]
for value in a['key_value_rows']:
    label=cells[7,value['row'],0];glyph=cells[7,value['row'],1];verified=''.join(label['printed_text'].split())==''.join(value['printed'].split());keyrows.append(dict(row=value['row'],label_cell=label['cell_id'],glyph_cell=glyph['cell_id'],observed_label_text=label['printed_text'],label_verified=verified,value=value,glyph_candidates=glyph['glyph_candidates'],foreign_glyph_observations=glyph['other_nonlayout']))
dump(out/'source_transcription_pairs.json',trans);dump(out/'source_key_rows.json',keyrows);bridge=join_supplied_tables(trans,keyrows);dump(out/'supplied_bridge.json',bridge)
dump(out/'summary.json',dict(all_complete=True,fixtures=12,table_cells=len(cells),source_transcription_pairs=len(trans),key_rows=len(keyrows),entry_status_counts=dict(collections.Counter(x['status'] for x in bridge['entries'])),unqualified_key_rows=bridge['unqualified_key_rows'],unmatched_key_glyphs=len(bridge['unmatched_key_glyphs']),foreign_key_glyph_observations=sum(len(r['foreign_glyph_observations']) for r in keyrows),no_answer_or_native_text_used=True,no_decoder_run_or_key_recovery=True));print(dict(statuses=dict(collections.Counter(x['status'] for x in bridge['entries'])),unqualified_rows=bridge['unqualified_key_rows'],unmatched_key_glyphs=len(bridge['unmatched_key_glyphs'])))
