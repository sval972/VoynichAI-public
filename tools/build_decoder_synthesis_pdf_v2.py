"""Render the E096 Markdown draft as an internal review PDF."""
import sys,re,json,html,hashlib
from pathlib import Path
from datetime import datetime,timezone
import reportlab
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT,TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PILImage
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];src=ROOT/'papers/decoder_controls/v0.2/manuscript.md';dest=ROOT/'output/pdf/voynich_decoder_controls_v0_2.pdf';assert not dest.exists();dest.parent.mkdir(parents=True,exist_ok=True);fonts=Path(reportlab.__file__).parent/'fonts'
for name,file in [('Vera','Vera.ttf'),('VeraBold','VeraBd.ttf'),('VeraItalic','VeraIt.ttf')]:pdfmetrics.registerFont(TTFont(name,str(fonts/file)))
pdfmetrics.registerFontFamily('Vera',normal='Vera',bold='VeraBold',italic='VeraItalic',boldItalic='VeraBold')
styles={
 'title':ParagraphStyle('Title',fontName='VeraBold',fontSize=19,leading=24,textColor=colors.HexColor('#173b4c'),spaceAfter=12),
 'body':ParagraphStyle('Body',fontName='Vera',fontSize=9.3,leading=13.0,spaceAfter=6,splitLongWords=True),
 'h2':ParagraphStyle('H2',fontName='VeraBold',fontSize=12,leading=16,spaceBefore=13,spaceAfter=7,keepWithNext=True,textColor=colors.HexColor('#173b4c')),
 'h3':ParagraphStyle('H3',fontName='VeraBold',fontSize=10.2,leading=14,spaceBefore=9,spaceAfter=5,keepWithNext=True),
 'caption':ParagraphStyle('Caption',fontName='VeraItalic',fontSize=8.2,leading=11.4,spaceBefore=5,spaceAfter=10),
 'cell':ParagraphStyle('Cell',fontName='Vera',fontSize=8.3,leading=11,spaceAfter=0),
 'headcell':ParagraphStyle('HeadCell',fontName='VeraBold',fontSize=8.3,leading=11,textColor=colors.white),
 'reference':ParagraphStyle('Reference',fontName='Vera',fontSize=8.2,leading=11.0,spaceAfter=6,splitLongWords=True),
 'equation':ParagraphStyle('Equation',fontName='Courier',fontSize=8.4,leading=12,spaceBefore=3,spaceAfter=7,leftIndent=8),
}
def markup(s):
 s=html.escape(s);s=re.sub(r'`([^`]+)`',r'<font name="Courier">\1</font>',s)
 def link(m):
  u=m.group(0).rstrip('.');tail=m.group(0)[len(u):];return '<link href="'+u+'" color="#1d617a">'+u+'</link>'+tail
 return re.sub(r'https?://[^\s<>]+',link,s)
class DraftDoc(SimpleDocTemplate):
 def afterFlowable(self,flowable):
  if isinstance(flowable,Paragraph) and flowable.style.name in ['H2','H3']:
   level=0 if flowable.style.name=='H2' else 1;name='section_'+str(len(self._names));self._names.append(name);self.canv.bookmarkPage(name);self.canv.addOutlineEntry(flowable.getPlainText(),name,level=level,closed=False)
def footer(canvas,doc):
 canvas.saveState();canvas.setStrokeColor(colors.HexColor('#cbd6dc'));canvas.line(54,43,541,43);canvas.setFont('Vera',7.5);canvas.setFillColor(colors.HexColor('#48616e'));canvas.drawString(54,30,'VoynichAI - internal research draft v0.2 - not peer reviewed');canvas.drawRightString(541,30,str(doc.page));canvas.restoreState()
lines=src.read_text(encoding='utf-8').splitlines();story=[];i=0;references=False
while i<len(lines):
 line=lines[i].strip()
 if not line:i+=1;continue
 if line.startswith('# '):story.append(Paragraph(markup(line[2:]),styles['title']));i+=1;continue
 if line.startswith('## '):
  references=line[3:]=='References';story.append(Paragraph(markup(line[3:]),styles['h2']));i+=1;continue
 if line.startswith('### '):story.append(Paragraph(markup(line[4:]),styles['h3']));i+=1;continue
 if line.startswith('|'):
  rows=[]
  while i<len(lines) and lines[i].strip().startswith('|'):
   raw=lines[i].strip();i+=1
   if re.fullmatch(r'[|: \-]+',raw):continue
   rows.append([c.strip() for c in raw.strip('|').split('|')])
  count=len(rows[0]);widths={3:[175,156,156],4:[85,134,134,134],5:[80,102,102,101,102],6:[90,79,79,79,80,80]}[count]
  if rows[0][0]=='Registered criterion':widths=[247,80,80,80]
  if rows[0][0]=='View/source':widths=[120,55,235,77]
  if rows[0][0]=='Control/model' and count==5:widths=[110,65,110,132,70]
  if rows[0][0]=='Control/position':widths=[135,55,148,149]
  data=[[Paragraph(markup(c),styles['headcell'] if n==0 else styles['cell']) for c in row] for n,row in enumerate(rows)];table=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT');table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#1d617a')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#f1f5f7'),colors.white]),('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#bdcbd2'))]));items=[table,Spacer(1,3)]
  while i<len(lines) and not lines[i].strip():i+=1
  if i<len(lines) and lines[i].startswith('Table '):items.append(Paragraph(markup(lines[i]),styles['caption']));i+=1
  story.append(KeepTogether(items));continue
 if line.startswith('!['):
  m=re.fullmatch(r'!\[([^]]*)\]\(([^)]+)\)',line);path=src.parent/m.group(2)
  with PILImage.open(path) as im:w,h=im.size
  picture=Image(str(path),width=487,height=487*h/w);i+=1
  while i<len(lines) and not lines[i].strip():i+=1
  if i<len(lines) and lines[i].startswith('Figure '):story.append(KeepTogether([picture,Paragraph(markup(lines[i]),styles['caption'])]));i+=1
  else:story.append(picture)
  continue
 parts=[line];i+=1
 while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','![')):
  parts.append(lines[i].strip());i+=1
 para=' '.join(parts);style=styles['reference'] if references else styles['caption'] if para.startswith('Table ') else styles['equation'] if para.startswith('`') and para.endswith('`') else styles['body'];item=Paragraph(markup(para),style);story.append(KeepTogether([item]) if para.startswith('This work was conducted with AI-assisted') else item)
doc=DraftDoc(str(dest),pagesize=(595,842),leftMargin=54,rightMargin=54,topMargin=48,bottomMargin=58,title='When dictionary matches mislead: source dependence, order and preserved final forms',author='VoynichAI internal research draft',subject='Adaptive methods study; no decipherment or publication novelty claimed');doc._names=[];doc.build(story,onFirstPage=footer,onLaterPages=footer);reader=PdfReader(dest);texts=[p.extract_text() or '' for p in reader.pages];assert all(len(t)>60 for t in texts);meta=dict(created_utc=datetime.now(timezone.utc).isoformat(),markdown=src.relative_to(ROOT).as_posix(),markdown_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),pdf=dest.relative_to(ROOT).as_posix(),pdf_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),pages=len(reader.pages),page_text_characters=[len(t) for t in texts],builder_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),visual_qa_pending=True);(ROOT/'results/E096/v1/pdf_build.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8');print(meta)
