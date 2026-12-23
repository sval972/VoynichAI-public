from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E951_io as io
from pypdf.errors import PdfReadError
role,source,out=sys.argv[1:];assert role in ['A','B']and io.local(out).is_relative_to(R/io.BASE)and(source==io.RAW or io.local(source).is_relative_to(R/(io.BASE+'/qualification')))
io.local(out).mkdir(exist_ok=False);io.local(out+'/text').mkdir();before=io.sha(source);r=io.read(io.REG)
count=None;encrypted=None;result=None;status='SOURCE_CONTRACT_REFUSAL';children=[];error=None;texts=[];rows=[];ParserError=PdfReadError
try:
 if role=='A':
  from pypdf import PdfReader
  reader=PdfReader(io.local(source),strict=True);encrypted=bool(reader.is_encrypted)
  if encrypted:raise ValueError('encrypted')
  count=len(reader.pages)
  if not 1<=count<=6:raise ValueError('pages')
  for i in range(count):texts.append(reader.pages[i].extract_text())
  from tools.E951_text_A import derive
  from tools.E951_outline_A import project
 else:
  command=[io.PDFINFO,'-f','1','-l','1','-enc','UTF-8',str(io.local(source))];t=io.owned(command,out+'/pdfinfo',20);io.write(out+'/pdfinfo_terminal.json',t);children.append(out+'/pdfinfo_terminal.json')
  if t['timeout']or not t['child_ended']:raise TimeoutError('pdfinfo')
  if t['returncode']:raise ValueError('input refusal')
  info=io.local(t['stdout_raw']['path']).read_bytes().decode('utf8','strict');lines=info.splitlines();counts=[x.split(':',1)[1].strip()for x in lines if x.startswith('Pages:')];enc=[x.split(':',1)[1].strip()for x in lines if x.startswith('Encrypted:')]
  if len(counts)!=1 or not counts[0].isascii()or not counts[0].isdigit()or len(enc)!=1:raise ValueError('metadata')
  count=int(counts[0]);encrypted=enc[0]!='no'
  if encrypted or not 1<=count<=6:raise ValueError('pages/encryption')
  import pypdfium2
  ParserError=pypdfium2.PdfiumError
  with pypdfium2.PdfDocument(str(io.local(source)))as reader:
   if len(reader)!=count:raise ValueError('count disagreement')
   for i in range(count):
    page=reader[i]
    try:
     textpage=page.get_textpage()
     try:texts.append(textpage.get_text_bounded(errors='strict'))
     finally:textpage.close()
    finally:page.close()
  from tools.E951_text_B import derive
  from tools.E951_outline_B import project
 for i,text in enumerate(texts,1):
  if type(text)is not str or len(text)>20000:raise ValueError('text cap')
  path=out+'/text/p'+str(i)+'.txt';io.local(path).open('xb').write(text.encode('utf8','strict'));rows.append(dict(PDF_page=i,path=path,sha256=io.sha(path),scalars=len(text)))
 result=dict(identity=derive(texts[0],r['target_title'],r['target_author_literals']),outline=project(texts));status='COMPLETE'
except(TimeoutError,OSError)as e:status='PARTIAL_REQUIRED_PDF_SUBPROCESS';error=type(e).__name__
except(ValueError,UnicodeError,TypeError,OverflowError,RecursionError,PdfReadError,ParserError)as e:error=type(e).__name__
assert io.sha(source)==before
io.write(out+'/result.json',dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,error_type=error,source_SHA256=before,page_count=count,encrypted=encrypted,result=result,children=children,retained_page_texts=rows,physical_pages=list(range(1,count+1))if status=='COMPLETE'else None,text_extraction_only=True,no_image_pixel_decode_or_render_requested=True))
