from pathlib import Path
from io import BytesIO
from hashlib import sha256
import sys,collections
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str(Path('environments/E560_pypdf610').resolve()))
from pypdf import PdfReader
from pypdf._codecs import charset_encoding
import fontTools
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from src.corpus.font_outline_identity import canonical,simple_winansi_mapping,cid_mapping,cid_width
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','source_code_freeze','source_code_v2_freeze']:verify_bindings(load('data/metadata/E679_'+n+'.json')['bindings'])
for path,h in load('data/metadata/E679_source_code_freeze.json')['external_runtime_bindings'].items():assert sha(path)==h
check_guard('E679_INDEPENDENT_OUTLINE_QUALIFICATION');assert load('results/E679/v1/QUALIFICATION/independent_audit.json')['all_complete'];cells=read('results/E676/v1/ASSOCIATION_V2/all_table_cells.jsonl.gz');units=collections.defaultdict(list)
for cell in cells:
    for field in ['glyph_candidates','layout_code_units']:
        for glyph in cell[field]:units[tuple(glyph['font_object']),glyph['encoded_hex']].append(dict(cell_id=cell['cell_id'],role=field,source_reference=glyph['source_reference']))
r=PdfReader('data/raw/authentic_ciphers/LR080_delivery_v2/paper_2011/hop_0.body');out=Path('results/E679/v1/FONTS_V2');out.mkdir(exist_ok=False);meta=[];unitrows=[]
for fid in [25,84]:
    assert not Path('cache/E679_STOP_AFTER_CURRENT_FONT').exists(),'Registered font-stop checkpoint'
    parent=r.get_object(fid);descendant=parent if fid==25 else parent['/DescendantFonts'][0].get_object();descriptor=descendant['/FontDescriptor'];fontref=descriptor.raw_get('/FontFile2');raw=fontref.get_object().get_data();target=out/('font_%d.ttf'%fid);target.write_bytes(raw);tt=TTFont(BytesIO(raw),lazy=False,recalcBBoxes=False,recalcTimestamp=False);order=tt.getGlyphOrder();glyphset=tt.getGlyphSet();em=tt['head'].unitsPerEm;cmaps=[]
    if 'cmap' in tt:
        for table in tt['cmap'].tables:cmaps.append(dict(platform_id=table.platformID,encoding_id=table.platEncID,format=table.format,language=table.language,mapping={int(k):tt.getGlyphID(v) for k,v in table.cmap.items()}))
    if fid==25:gate=str(parent['/Subtype'])=='/TrueType' and str(parent.get('/Encoding'))=='/WinAnsiEncoding';mapdata=None;wmeta=dict(first_char=int(parent['/FirstChar']),last_char=int(parent['/LastChar']),widths=[str(x) for x in parent['/Widths']])
    else:
        gate=str(parent['/Subtype'])=='/Type0' and str(parent['/Encoding'])=='/Identity-H' and str(descendant['/Subtype'])=='/CIDFontType2';actualmap=descendant.get('/CIDToGIDMap');mapdata='Identity' if str(actualmap)=='/Identity' else actualmap.get_object().get_data() if hasattr(actualmap,'get_object') else None;wmeta=dict(W=(descendant['/W'] if '/W' in descendant else []),DW=str((descendant['/DW'] if '/DW' in descendant else 1000)))
        if isinstance(mapdata,bytes):(out/'font_84_CIDToGIDMap.bin').write_bytes(mapdata)
    meta.append(dict(global_font_object=[fid,0],fontfile_object=[fontref.idnum,fontref.generation],fontfile_path=target.as_posix(),fontfile_sha256=sha(target),fontfile_bytes=len(raw),font_subtype=str(parent['/Subtype']),encoding=str(parent.get('/Encoding')),descriptor_flags=int(descriptor.get('/Flags',0)),descendant_subtype=None if fid==25 else str(descendant['/Subtype']),CIDToGIDMap='NOT_APPLICABLE' if fid==25 else 'Identity' if mapdata=='Identity' else 'STREAM' if isinstance(mapdata,bytes) else 'UNKNOWN',mapping_gate=gate,units_per_em=em,num_glyphs=len(order),glyph_order=order,cmap_tables=cmaps,pdf_width_metadata=wmeta))
    selector={i:c for i,c in enumerate(charset_encoding['/WinAnsiEncoding'])}
    for (fontid,encoded),refs in sorted(units.items()):
        if fontid!=(fid,0):continue
        mapping=simple_winansi_mapping(encoded,selector,cmaps) if fid==25 else cid_mapping(encoded,len(order),mapdata)
        if not gate:mapping=dict(status='UNKNOWN_SOURCE_FONT_MAPPING_PRECONDITION',glyph_id=None)
        rec=dict(font_object=[fid,0],encoded_hex=encoded,source_references=refs,mapping=mapping,canonical=None,raw_decomposed_recording=None,glyph_name=None,pdf_declared_width=None)
        if mapping['status']=='QUALIFIED':
            gid=mapping['glyph_id'];name=order[gid];pen=DecomposingRecordingPen(glyphset,skipMissingComponents=False,reverseFlipped=False);glyphset[name].draw(pen);adv,lsb=tt['hmtx'].metrics[name]
            if fid==25:
                code=int(encoded,16);first=int(parent['/FirstChar']);width=parent['/Widths'][code-first] if 0<=code-first<len(parent['/Widths']) else None
            else:width=cid_width(mapping['cid'],(descendant['/W'] if '/W' in descendant else []),(descendant['/DW'] if '/DW' in descendant else 1000))
            rec.update(glyph_name=name,raw_decomposed_recording=pen.value,units_per_em=em,advance=adv,left_side_bearing=lsb,pdf_declared_width=None if width is None else str(width))
            if width is not None:rec['canonical']=canonical(pen.value,em,adv,lsb,width)
        unitrows.append(rec)
    tt.close()
dump(out/'font_program_metadata.json',meta);savegz(out/'all_used_units.jsonl.gz',unitrows);dump(out/'summary.json',dict(all_complete=True,font_programs=2,used_units=len(unitrows),font_unit_counts=dict(collections.Counter(str(x['font_object']) for x in unitrows)),mapping_statuses=dict(collections.Counter(x['mapping']['status'] for x in unitrows)),empty_qualified_programs=sum(x['canonical'] is not None and not x['canonical']['nonempty'] for x in unitrows),fontTools_version=fontTools.__version__,no_answers_images_or_alias_classification_used=True));print(dict(fonts=[(m['global_font_object'],m['descriptor_flags'],[(t['platform_id'],t['encoding_id']) for t in m['cmap_tables']]) for m in meta],used_units=len(unitrows),mapping_statuses=dict(collections.Counter(x['mapping']['status'] for x in unitrows))))
