from pathlib import Path
import sys,os,importlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1090_common as io
assert io.verify();assert io.prior.context()=='bundled';role,dest=sys.argv[1:];assert role in ['GENERATOR','A','B'];s=io.read(io.prior.SPEC)
if role=='GENERATOR':
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject as D,NameObject as N,ArrayObject as A,NumberObject as Num,DecodedStreamObject as Stream
    io.owned(io.BASE+'/owned').mkdir(parents=True,exist_ok=False);io.owned(io.BASE+'/owned/.gitattributes').open('x',encoding='ascii').write('*.pdf -text -diff\n');records={}
    for name in io.NAMES:
        writer=PdfWriter();writer.add_blank_page(width=100,height=100);page=writer.add_blank_page(width=100,height=100)
        font=D({N('/Type'):N('/Font'),N('/Subtype'):N('/TrueType'if name=='nested_unsupported'else'/Type1'),N('/BaseFont'):N('/E1090UnembeddedFont'if name=='nested_unsupported'else'/Helvetica')});fontref=writer._add_object(font);formref=None
        content=Stream()
        if name=='control':page[N('/Resources')]=D({N('/Font'):D({N('/F1'):fontref})});content.set_data(b'BT /F1 12 Tf 10 10 Td (OWNED) Tj ET\n')
        else:
            form=Stream();form.set_data(b'BT /Fbad 12 Tf 10 10 Td (OWNED) Tj ET\n');form.update({N('/Type'):N('/XObject'),N('/Subtype'):N('/Form'),N('/BBox'):A([Num(0),Num(0),Num(100),Num(100)]),N('/Resources'):D({N('/Font'):D({N('/Fbad'):fontref})})});formref=writer._add_object(form);page[N('/Resources')]=D({N('/XObject'):D({N('/Fm'):formref})});content.set_data(b'q /Fm Do Q\n')
        page[N('/Contents')]=writer._add_object(content);path=io.BASE+'/owned/'+name+'.pdf'
        with io.owned(path).open('xb')as f:writer.write(f)
        records[name]=dict(name=name,path=path,bytes=io.owned(path).stat().st_size,SHA256=io.sha(path),page2_xref=page.indirect_reference.idnum,font_xref=fontref.idnum,form_xref=None if formref is None else formref.idnum,expected_page_count=2)
    value=dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),records=records,source_document_APIs=0,new_PDFs_are_owned_synthetic_fixtures=True)
else:
    sys.path.insert(0,str(io.local(s['MuPDF_target'])));manifest=io.read(io.BASE+'/generator.json');records={}
    for name in io.NAMES:
        row=manifest['records'][name];assert io.sha(row['path'])==row['SHA256']and io.owned(row['path']).stat().st_size==row['bytes'];records[name]=importlib.import_module('tools.E1089_font_'+role).inspect(io.owned(row['path']),2,s);assert io.sha(row['path'])==row['SHA256']
    value=dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),records=records,source_document_APIs=0)
io.write(dest,value)
