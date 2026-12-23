from pathlib import Path
import sys,os,re,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E942_io as io
from pypdf.errors import PdfReadError
role,source,out=sys.argv[1:];assert role in ['A','B']and io.local(out).is_relative_to(R/io.BASE)and(source==io.RAW or io.local(source).is_relative_to(R/(io.BASE+'/qualification')))
io.local(out).mkdir(exist_ok=False);r=io.read(io.REG);before=io.sha(source);count=None;encrypted=None;result=None;status='SOURCE_CONTRACT_REFUSAL';children=[];error=None
try:
 if role=='A':
  from pypdf import PdfReader
  reader=PdfReader(io.local(source),strict=True);encrypted=bool(reader.is_encrypted)
  if encrypted:raise ValueError('encrypted')
  count=len(reader.pages)
  if not 1<=count<=64:raise ValueError('pages')
  text=reader.pages[0].extract_text()
  from tools.E942_text_A import derive
 else:
  deadline=time.monotonic()+20
  command=[io.PDFINFO,'-f','1','-l','1','-enc','UTF-8',str(io.local(source))];t=io.owned(command,out+'/pdfinfo',20);io.write(out+'/pdfinfo_terminal.json',t);children.append(out+'/pdfinfo_terminal.json')
  if t['timeout']or not t['child_ended']:raise TimeoutError('pdfinfo')
  if t['returncode']:raise ValueError('input refusal')
  info=io.local(t['stdout_raw']['path']).read_text('utf8',errors='strict');lines=info.splitlines();counts=[x.split(':',1)[1].strip()for x in lines if x.startswith('Pages:')];enc=[x.split(':',1)[1].strip()for x in lines if x.startswith('Encrypted:')]
  if len(counts)!=1 or not counts[0].isascii()or not counts[0].isdigit()or len(enc)!=1:raise ValueError('metadata')
  count=int(counts[0]);encrypted=enc[0]!='no'
  if encrypted or not 1<=count<=64:raise ValueError('pages/encryption')
  import pypdfium2
  with pypdfium2.PdfDocument(str(io.local(source)))as document:
   if len(document)!=count:raise ValueError('PDFium/Poppler count disagreement')
   page=document[0]
   try:
    textpage=page.get_textpage()
    try:text=textpage.get_text_bounded(errors='strict')
    finally:textpage.close()
   finally:page.close()
  from tools.E942_text_B import derive
 if type(text)is not str or len(text)>20000:raise ValueError('text cap')
 textpath=out+'/first_page.txt'
 io.local(textpath).open('xb').write(text.encode('utf8','strict'))
 result=derive(text,r['target_title'],r['target_author_literals']);status='COMPLETE'
except(TimeoutError,RuntimeError,OSError)as e:status='PARTIAL_REQUIRED_PDF_SUBPROCESS';error=type(e).__name__
except(ValueError,UnicodeError,TypeError,OverflowError,RecursionError,PdfReadError)as e:error=type(e).__name__
assert io.sha(source)==before
io.write(out+'/result.json',dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,error_type=error,source_SHA256=before,page_count=count,encrypted=encrypted,result=result,children=children,text_extraction_only=True,physical_pages=[1],no_image_pixel_decode_or_render_requested=True))
