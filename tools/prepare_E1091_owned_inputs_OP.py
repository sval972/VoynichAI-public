"""Owned generator under full actual bundled gate; no source document is opened."""
from pathlib import Path
import sys,hashlib,shutil
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1091_io as io
from tools.E1091_owned_fixture_check import check
MANIFEST='data/metadata/E1091_owned_code_manifest_v1.json';assert io.verify(MANIFEST,'bundled');s=io.read(io.SPEC)
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject as D,NameObject as N,ArrayObject as A,NumberObject as Num,DecodedStreamObject as Stream
root=io.BASE+'/qualification';io.owned(root).mkdir(parents=True,exist_ok=False);io.owned(root+'/.gitattributes').open('x',encoding='ascii').write('*.pdf -text -diff\n*.bin -text -diff\n');inputs=root+'/inputs';io.owned(inputs).mkdir();records={}
for name,row in io.read('results/E1090/v1/generator.json')['records'].items():
    path=inputs+'/E1090_'+name+'.pdf';raw=io.local(row['path']).read_bytes();assert len(raw)==row['bytes']and io.sha(row['path'])==row['SHA256'];io.owned(path).open('xb').write(raw);records['E1090_'+name]=dict(path=path,bytes=len(raw),SHA256=io.sha(path),count=2,profile=True,supported=name!='nested_unsupported',unique_fonts=1,prior_owned_path=row['path'],independent_oracle='Preserved E1090 literal object checker and original graph construction.')
def fixture(name,kind,depth=0,number=1):
    writer=PdfWriter();writer.add_blank_page(width=100,height=100);page=writer.add_blank_page(width=100,height=100);fontrefs=[];formrefs=[];links=[];parent=writer._pages;pageid=page.indirect_reference.idnum
    def font(base='Helvetica',sub='Type1'):
        ref=writer._add_object(D({N('/Type'):N('/Font'),N('/Subtype'):N('/'+sub),N('/BaseFont'):N('/'+base)}));fontrefs.append(ref);return ref
    def form():
        obj=Stream();obj.set_data(b'q Q\n');obj.update({N('/Type'):N('/XObject'),N('/Subtype'):N('/Form'),N('/BBox'):A([Num(0),Num(0),Num(100),Num(100)]),N('/Resources'):D()});ref=writer._add_object(obj);formrefs.append(ref);return obj,ref
    resource=D();content=Stream();content.set_data(b'q Q\n');profile=True;supported=True;unique=1
    if kind in ['chain','dag','cycle']:
        f=font();nodes=[form()for _ in range(depth if kind=='chain'else 2 if kind=='cycle'else 1)];first=nodes[0][1]
        resource[N('/XObject')]=D({N('/Left'):first,N('/Right'):first})if kind=='dag'else D({N('/Top'):first});links.append((pageid,'/Left'if kind=='dag'else'/Top',first.idnum));content.set_data(b'q /Left Do /Right Do Q\n'if kind=='dag'else b'q /Top Do Q\n')
        if kind=='dag':links.append((pageid,'/Right',first.idnum))
        for i,(obj,ref)in enumerate(nodes):
            if i+1<len(nodes)or kind=='cycle':
                nxt=nodes[(i+1)%len(nodes)][1];obj[N('/Resources')]=D({N('/XObject'):D({N('/Next'):nxt})});obj.set_data(b'q /Next Do Q\n');links.append((ref.idnum,'/Next',nxt.idnum))
            else:obj[N('/Resources')]=D({N('/Font'):D({N('/F1'):f})});obj.set_data(b'BT /F1 12 Tf 10 10 Td (OWNED) Tj ET\n');links.append((ref.idnum,'/F1',f.idnum))
        profile=kind!='cycle'and depth<=16
    elif kind=='inherited':
        f=font();writer.get_object(parent)[N('/Resources')]=D({N('/Font'):D({N('/F1'):f})});links.append((parent.idnum,'/F1',f.idnum));content.set_data(b'BT /F1 12 Tf 10 10 Td (OWNED) Tj ET\n')
    elif kind=='direct_font':resource[N('/Font')]=D({N('/F1'):D({N('/Type'):N('/Font'),N('/Subtype'):N('/Type1'),N('/BaseFont'):N('/Helvetica')})});profile=False;unique=None
    elif kind=='pattern':
        f=font();pattern=Stream();pattern.set_data(b'q Q\n');pattern.update({N('/Type'):N('/Pattern'),N('/PatternType'):Num(1)});pr=writer._add_object(pattern);resource[N('/Font')]=D({N('/F1'):f});resource[N('/Pattern')]=D({N('/P1'):pr});links.extend([(pageid,'/F1',f.idnum),(pageid,'/P1',pr.idnum)]);profile=False
    elif kind=='ext_font':
        f=font();state=writer._add_object(D({N('/Type'):N('/ExtGState'),N('/Font'):A([f,Num(12)])}));resource[N('/ExtGState')]=D({N('/GS1'):state});links.append((pageid,'/GS1',state.idnum));profile=False
    elif kind=='type3_resources':
        other=font();glyph=Stream();glyph.set_data(b'0 0 d0\n');glyphref=writer._add_object(glyph);obj=D({N('/Type'):N('/Font'),N('/Subtype'):N('/Type3'),N('/BaseFont'):N('/OwnedType3'),N('/CharProcs'):D({N('/a'):glyphref}),N('/Resources'):D({N('/Font'):D({N('/Other'):other})})});f=writer._add_object(obj);fontrefs.append(f);resource[N('/Font')]=D({N('/F1'):f});links.extend([(pageid,'/F1',f.idnum),(f.idnum,'/Other',other.idnum)]);profile=False
    elif kind=='font_cap':
        mapping=D()
        for i in range(number):
            f=font();alias='/F'+str(i);mapping[N(alias)]=f;links.append((pageid,alias,f.idnum))
        resource[N('/Font')]=mapping;unique=number;profile=number<=128
    elif kind=='image_leaf':
        f=font();resource[N('/Font')]=D({N('/F1'):f});im=Stream();im.set_data(b'\xff\xff\xff');im.update({N('/Type'):N('/XObject'),N('/Subtype'):N('/Image'),N('/Width'):Num(1),N('/Height'):Num(1),N('/BitsPerComponent'):Num(8),N('/ColorSpace'):N('/DeviceRGB')});ref=writer._add_object(im);resource[N('/XObject')]=D({N('/Im1'):ref});links.extend([(pageid,'/F1',f.idnum),(pageid,'/Im1',ref.idnum)]);content.set_data(b'BT /F1 12 Tf 10 10 Td (OWNED) Tj ET\nq /Im1 Do Q\n')
    else:raise ValueError(kind)
    if kind=='inherited':page.pop('/Resources',None)
    else:page[N('/Resources')]=resource
    page[N('/Contents')]=writer._add_object(content);path=inputs+'/'+name+'.pdf'
    with io.owned(path).open('xb')as stream:writer.write(stream)
    oracle=dict(kind=kind,page2_xref=pageid,parent_xref=parent.idnum,font_xrefs=[r.idnum for r in fontrefs],form_xrefs=[r.idnum for r in formrefs],literal_links=links,expected_profile=profile,expected_supported=True if profile else None,expected_unique_fonts=unique if profile else None)
    raw=io.owned(path).read_bytes();assert check(raw,oracle);records[name]=dict(path=path,bytes=len(raw),SHA256=io.sha(path),count=2,profile=profile,supported=True if profile else None,unique_fonts=unique if profile else None,literal_oracle=oracle)
for args in [('chain3','chain',3),('shared_DAG','dag'),('inherited','inherited'),('direct_font','direct_font'),('cycle','cycle'),('pattern','pattern'),('ExtGState_Font','ext_font'),('Type3_Resources','type3_resources'),('fonts128','font_cap',0,128),('fonts129','font_cap',0,129),('depth16','chain',16),('depth17','chain',17),('image_leaf','image_leaf')]:fixture(*args)
for name,row in io.read('data/metadata/E1088_owned_fixtures.json')['fixtures'].items():
    if name not in ['encrypted','corrupt','missingEOF']:continue
    path=inputs+'/E1088_'+name+'.pdf';raw=io.local(row['path']).read_bytes();assert io.sha(row['path'])==row['SHA256'];io.owned(path).open('xb').write(raw);records['E1088_'+name]=dict(path=path,bytes=len(raw),SHA256=io.sha(path),count=row['count'],profile=None,supported=None,unique_fonts=None,expected_contract_refusal=True,prior_owned_path=row['path'])
io.write('data/metadata/E1091_owned_inputs_v1.json',dict(utc=io.now(),records=records,source_document_APIs=0,owned_images_not_decoded_or_emitted=True,owned_writer_shares_pypdf_with_readerA=True,independent_literal_graph_oracles=True));io.storage();print('E1091 synthetic graph controls/literal oracles and unchanged owned source copies prepared; no graph-reader or real-source execution.')
