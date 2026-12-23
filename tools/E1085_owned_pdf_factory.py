"""Bundled Python owned PDF fixture factory; no manuscript or web input."""
from pathlib import Path
import sys,io as bytesio
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from pypdf import PdfWriter
from tools.E896_common import write,sha,now
root='results/E1085/v1/qualification/pdf_fixtures';(R/root).mkdir(parents=True,exist_ok=False);records=[]
def create(name,count,encrypted=False,rotation=None,size=(72,100),alter=None):
    writer=PdfWriter()
    for i in range(count):
        p=writer.add_blank_page(width=size[0],height=size[1])
        if rotation is not None:p.rotate(rotation)
    if encrypted:writer.encrypt('OWNED_NOT_A_SOURCE_PASSWORD')
    buf=bytesio.BytesIO();writer.write(buf);raw=buf.getvalue()
    if alter=='missing_EOF':raw=raw.replace(b'%%EOF',b'XXEND')
    elif alter=='leading_junk':raw=b'OWNED'+raw
    path=root+'/'+name+'.bin';(R/path).open('xb').write(raw);records.append(dict(name=name,path=path,bytes=len(raw),SHA256=sha(path),known_owned_page_count=count,encrypted=encrypted,rotation=rotation,dimensions=list(size),alteration=alter))
create('one',1);create('three',3);create('rotated',2,rotation=90);create('maximum',512);create('excess',513);create('zero',0);create('encrypted',1,encrypted=True);create('missing_EOF',1,alter='missing_EOF');create('leading_junk',1,alter='leading_junk');create('geometry_over_cap',1,size=(1000001,100));create('negative_rotation',1,rotation=-90)
p=root+'/corrupt.bin';(R/p).open('xb').write(b'%PDF-1.4\nOWNED NO CONTAINER\n%%EOF\n');records.append(dict(name='corrupt',path=p,bytes=(R/p).stat().st_size,SHA256=sha(p),known_owned_page_count=None))
write('data/metadata/E1085_owned_PDF_fixtures.json',dict(utc=now(),creator_pid=__import__('os').getpid(),records=records,real_sources=0,document_text_or_images=0,pypdf_version=__import__('pypdf').__version__))
print('E1085 owned blank PDF fixtures generated; no source input, text or image extraction.')
