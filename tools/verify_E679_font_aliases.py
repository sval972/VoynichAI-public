"""Independent byte/GID/decomposition/fraction/all-pair audit.

Shared external PDF/TrueType parsing libraries; no producer mapping,
canonicalizer or pair comparator imported. Components expanded manually.
"""
from pathlib import Path
from io import BytesIO
from fractions import Fraction
from datetime import datetime,timezone
import sys,collections
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str(Path('environments/E560_pypdf610').resolve()))
from pypdf import PdfReader
from pypdf._codecs import charset_encoding
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from tools.run_positional_inventory import load,dump,sha
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','source_code_freeze','font_framing_failure_freeze','source_code_v2_freeze','unit_output_v2_freeze','comparison_output_v2_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E679_'+n+'.json')['bindings'])
for p,h in load('data/metadata/E679_source_code_freeze.json')['external_runtime_bindings'].items():assert sha(p)==h
for tag in ['E679_OUTLINE_IDENTITY_QUALIFICATION','E679_INDEPENDENT_OUTLINE_QUALIFICATION','E679_SOURCE_FONT_PROGRAM_FRAMING_V2','E679_CROSS_FONT_EXACT_COMPARISON_V2']:check_guard(tag)
assert load('results/E679/v1/QUALIFICATION/independent_audit.json')['all_complete'];r=PdfReader('data/raw/authentic_ciphers/LR080_delivery_v2/paper_2011/hop_0.body');rows=read('results/E679/v1/FONTS_V2/all_used_units.jsonl.gz');metas=load('results/E679/v1/FONTS_V2/font_program_metadata.json');units={};sources=collections.defaultdict(list)
for cell in read('results/E676/v1/ASSOCIATION_V2/all_table_cells.jsonl.gz'):
    for role in ['glyph_candidates','layout_code_units']:
        for g in cell[role]:sources[tuple(g['font_object']),g['encoded_hex']].append(dict(cell_id=cell['cell_id'],role=role,source_reference=g['source_reference']))
assert {(tuple(u['font_object']),u['encoded_hex']) for u in rows}==set(sources) and len(rows)==len(sources)==95
def compose(left,right):
    a,b,c,d,e,f=left;g,h,i,j,k,l=right
    return a*g+c*h,b*g+d*h,a*i+c*j,b*i+d*j,a*k+c*l+e,b*k+d*l+f
def rat(v,den=1):
    q=Fraction(str(v))/den;return [q.numerator,q.denominator]
def width_at(cid,table,default):
    found=[];i=0
    while i<len(table):
        start=int(table[i]);entry=table[i+1]
        if isinstance(entry,list):
            if start<=cid<start+len(entry):found.append(entry[cid-start])
            i+=2
        else:
            if start<=cid<=int(entry):found.append(table[i+2])
            i+=3
    assert not found or len({tuple(rat(v)) for v in found})==1
    return default if not found else found[0]
decomposition_commands=0
for meta in metas:
    fid=meta['global_font_object'][0];parent=r.get_object(fid);desc=parent if fid==25 else parent['/DescendantFonts'][0].get_object();raw=desc['/FontDescriptor']['/FontFile2'].get_data();assert raw==Path(meta['fontfile_path']).read_bytes() and len(raw)==meta['fontfile_bytes'] and sha(meta['fontfile_path'])==meta['fontfile_sha256'];assert raw==Path('results/E679/v1/FONTS/font_%d.ttf'%fid).read_bytes();tt=TTFont(BytesIO(raw),lazy=False,recalcBBoxes=False,recalcTimestamp=False);order=tt.getGlyphOrder();gs=tt.getGlyphSet();em=tt['head'].unitsPerEm;assert order==meta['glyph_order'] and em==meta['units_per_em'] and len(order)==meta['num_glyphs'];assert int(desc['/FontDescriptor']['/Flags'])==meta['descriptor_flags'];actualcmaps=[]
    if 'cmap' in tt:
        for t in tt['cmap'].tables:actualcmaps.append(dict(platform_id=t.platformID,encoding_id=t.platEncID,format=t.format,language=t.language,mapping={str(k):tt.getGlyphID(name) for k,name in t.cmap.items()}))
    assert meta['cmap_tables']==actualcmaps
    def flattened(name,matrix=(1,0,0,1,0,0),active=()):
        if name in active or len(active)>16:raise ValueError('Recursive/missing component cannot silently vanish')
        pen=RecordingPen();gs[name].draw(pen);result=[]
        for op,args in pen.value:
            if op=='addComponent':result.extend(flattened(args[0],compose(matrix,args[1]),active+(name,)));continue
            assert op in ['moveTo','lineTo','qCurveTo','curveTo','closePath','endPath'];points=[]
            for p in args:
                if p is None:points.append(None)
                else:
                    x,y=p;a,b,c,d,e,f=matrix;points.append([a*x+c*y+e,b*x+d*y+f])
            result.append([op,points])
        return result
    for u in rows:
        if u['font_object']!=[fid,0]:continue
        assert u['source_references']==sources[tuple(u['font_object']),u['encoded_hex']];rawcode=bytes.fromhex(u['encoded_hex']);mapping=u['mapping'];assert mapping['status']=='QUALIFIED'
        if fid==25:
            assert parent['/Subtype']=='/TrueType' and parent['/Encoding']=='/WinAnsiEncoding';code=rawcode[0];selector=charset_encoding['/WinAnsiEncoding'][code];cmaps=[t for t in tt['cmap'].tables if (t.platformID,t.platEncID)==(3,1)];gids=[tt.getGlyphID(t.cmap[ord(selector)]) for t in cmaps];assert gids and len(set(gids))==1 and gids[0]!=0;gid=gids[0];assert mapping['candidate_glyph_ids']==gids and mapping['selector_unicode']==ord(selector);width=parent['/Widths'][code-int(parent['/FirstChar'])]
        else:
            assert parent['/Subtype']=='/Type0' and parent['/Encoding']=='/Identity-H' and desc['/Subtype']=='/CIDFontType2';cid=int.from_bytes(rawcode,'big');assert len(rawcode)==2 and mapping['cid']==cid;cm=desc['/CIDToGIDMap'];gid=cid if str(cm)=='/Identity' else int.from_bytes(cm.get_data()[2*cid:2*cid+2],'big');width=width_at(cid,desc['/W'] if '/W' in desc else [],desc['/DW'] if '/DW' in desc else 1000)
        assert gid==mapping['glyph_id'] and 0<gid<len(order);name=order[gid];assert name==u['glyph_name'];record=flattened(name);assert record==u['raw_decomposed_recording'];decomposition_commands+=len(record);advance,lsb=tt['hmtx'].metrics[name];assert advance==u['advance'] and lsb==u['left_side_bearing'] and str(width)==u['pdf_declared_width'];commands=[[op,[None if p is None else [rat(p[0],em),rat(p[1],em)] for p in ps]] for op,ps in record];canon=dict(commands=commands,advance=rat(advance,em),left_side_bearing=rat(lsb,em),pdf_width=rat(width),nonempty=any(op in ['moveTo','lineTo','qCurveTo','curveTo'] for op,_ in record));assert canon==u['canonical'];units[tuple(u['font_object']),u['encoded_hex']]=canon
    tt.close()
pairs=load('results/E679/v1/COMPARISON_V2/all_cross_font_pairs.json');expectedkeys={(a,b) for a in units for b in units if a[0]==(25,0) and b[0]==(84,0)};actualkeys=set();counts=collections.Counter();aliases=[]
for pair in pairs:
    ak=(tuple(pair['a']['font_object']),pair['a']['encoded_hex']);bk=(tuple(pair['b']['font_object']),pair['b']['encoded_hex']);actualkeys.add((ak,bk));a=units[ak];b=units[bk]
    if not a['nonempty'] or not b['nonempty']:status='EMPTY_OUTLINE_RETAINED'
    elif a['commands']!=b['commands']:status='OUTLINE_MISMATCH'
    elif (a['advance'],a['left_side_bearing'])!=(b['advance'],b['left_side_bearing']):status='METRICS_MISMATCH'
    elif a['pdf_width']!=b['pdf_width']:status='PDF_WIDTH_MISMATCH'
    else:status='QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS';aliases.append(pair)
    assert status==pair['status'];counts[status]+=1
assert actualkeys==expectedkeys and len(pairs)==len(expectedkeys)==276;assert aliases==load('results/E679/v1/COMPARISON_V2/qualified_program_aliases.json');assert dict(counts)==load('results/E679/v1/COMPARISON_V2/summary.json')['statuses'];assert len(aliases)==1
dump(Path('results/E679/v1/independent_audit.json'),dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),font_programs=2,used_units=95,source_embedded_font_bytes=34536,decomposed_commands=decomposition_commands,cross_pairs=276,statuses=dict(counts),qualified_aliases=aliases,manual_recursive_component_expansion=True,no_producer_mapping_canonicalizer_comparator_imports=True,external_pypdf_fontTools_shared=True,no_answers_images_or_key_extension=True));print(dict(all_complete=True,units=95,pairs=276,aliases=aliases))
