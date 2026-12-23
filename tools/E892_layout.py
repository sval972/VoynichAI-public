"""Producer fixed text layout and rational fit geometry; no target imports."""
import math
def fit(w,h,size=224):
 if any(type(v)is not int or v<=0 for v in [w,h,size]):raise ValueError('POSITIVE_INTEGER_SIZE')
 if w>=h:nw=size;nh=(2*h*size+w)//(2*w)
 else:nh=size;nw=(2*w*size+h)//(2*h)
 if min(nw,nh)<1:raise ValueError('ZERO_ROUNDED_EDGE')
 x=(size-nw)//2;y=(size-nh)//2;return [nw,nh,x,y,size-nw-x,size-nh-y]
def wrap(text,measure,width):
 if type(text)is not str or not text or ' '.join(text.split())!=text:raise ValueError('CANONICAL_WHITESPACE')
 words=text.split(' ');lines=[];line=''
 for word in words:
  if math.ceil(measure(word))>width:raise ValueError('OVERWIDE_WORD')
  candidate=word if not line else line+' '+word
  if math.ceil(measure(candidate))<=width:line=candidate
  else:lines.append(line);line=word
 lines.append(line);assert ' '.join(lines)==text;return lines
def compile(text,font,reg):
 W,H=reg['canvas'];advance=reg['line_advance'];lines=wrap(text,font.getlength,W-2*reg['margin']);height=advance*len(lines)
 if height>H-2*reg['margin']:raise ValueError('BLOCK_CLIPPING')
 top=(H-height)//2;records=[]
 for i,line in enumerate(lines):
  width=math.ceil(font.getlength(line));bbox=list(font.getbbox(line,anchor='lt'));x=(W-width)//2;y=top+i*advance
  if bbox[3]-bbox[1]>advance or x+bbox[0]<reg['margin'] or x+bbox[2]>W-reg['margin'] or y+bbox[1]<reg['margin'] or y+bbox[3]>H-reg['margin']:raise ValueError('INK_CLIPPING')
  records.append(dict(text=line,width=width,bbox=bbox,x=x,y=y))
 return dict(lines=records,block_height=height,top=top,exact_heading_reconstruction=' '.join(lines)==text)
