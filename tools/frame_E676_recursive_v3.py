from pathlib import Path
from hashlib import sha256
import sys,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.pdf_font_resources import inventory,resolve_font,FontState,font_metadata
for n in ['preregistration','framing_freeze','syntax_repair_v2','framing_output_v2_freeze','recursive_v3_freeze']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_pdf_font_resources.py');assert suite.countTestCases()==12;tr=unittest.TextTestRunner(verbosity=2).run(suite);assert tr.wasSuccessful()
sys.path.insert(0,str(Path('environments/E560_pypdf610').resolve()));from pypdf import PdfReader
from pypdf.generic import TextStringObject,ByteStringObject
reader=PdfReader('data/raw/authentic_ciphers/LR080_delivery_v2/paper_2011/hop_0.body');out=Path('results/E676/v1/FRAMING_V3');out.mkdir(exist_ok=False);allfonts=[];operators=[];fragments=[]
for number in [3,7]:
    page=reader.pages[number-1];fontrows=inventory(page['/Resources']);allfonts.extend(dict(pdf_page=number,**r) for r in fontrows);state=FontState();counter=[0]
    def before(op,args,cm,tm):
        index=counter[0];counter[0]+=1;state.before(op,args)
        if op not in [b'Tj',b'TJ',b"'",b'"']:return
        values=args[0] if op==b'TJ' else args[-1:];pieces=[]
        for value in values:
            if isinstance(value,(TextStringObject,ByteStringObject)):
                try:raw=value.original_bytes;error=None
                except Exception as e:raw=None;error=dict(type=type(e).__name__,message=str(e))
                pieces.append(dict(kind='STRING',raw_hex=None if raw is None else raw.hex(),extracted_string=str(value),byte_recovery_error=error))
            else:pieces.append(dict(kind='ADJUSTMENT',value=float(value)))
        operators.append(dict(pdf_page=number,operation_index=index,operator=op.decode('ascii'),font_resource=state.font,font_size=state.size,font_resolution=resolve_font(state.font,fontrows),reported_cm=[float(x) for x in cm],reported_tm=[float(x) for x in tm],pieces=pieces,not_glyph_transcription=True))
    def after(op,args,cm,tm):state.after(op)
    def text(s,cm,tm,font,size):
        if not s:return
        ref=None if font is None else getattr(font,'indirect_reference',None);meta=None if font is None else font_metadata(ref if ref is not None else font)
        fragments.append(dict(pdf_page=number,fragment_index=sum(x['pdf_page']==number for x in fragments),text=s,reported_cm=[float(x) for x in cm],reported_tm=[float(x) for x in tm],font_size=float(size),actual_font_metadata=meta,locator_not_glyph_transcription=True))
    page.extract_text(visitor_operand_before=before,visitor_operand_after=after,visitor_text=text);assert not state.stack
savegz(out/'all_text_show_operations.jsonl.gz',operators);savegz(out/'actual_font_text_fragments.jsonl.gz',fragments);dump(out/'all_reachable_font_resources.json',allfonts)
dump(out/'summary.json',dict(all_complete=True,fixtures=12,font_resource_records=len(allfonts),font_objects=len({tuple(x['global_font_object']) for x in allfonts if x['global_font_object']}),text_show_operations=len(operators),text_fragments=len(fragments),unresolved_raw_operator_fonts=sum(x['font_resolution']['global_font_object'] is None for x in operators),raw_byte_recovery_failures=sum(p['byte_recovery_error'] is not None for x in operators for p in x['pieces'] if p['kind']=='STRING'),old_parent_only_inventory_preserved=True,no_new_render_or_view=True,no_table_cell_association_yet=True));print(dict(fonts=[(x['pdf_page'],x['resource_path'],x['resource_name'],x['BaseFont'],x['global_font_object']) for x in allfonts],operators=len(operators)))
