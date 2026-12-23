"""Reference separately enumerates maximal fitting prefixes and coordinates."""
from decimal import Decimal,ROUND_HALF_UP
from math import ceil
def fit(w,h,size=224):
 if not all(type(v)is int and v>0 for v in (w,h,size)):raise ValueError('DIMENSIONS')
 ratio=Decimal(size)/Decimal(max(w,h));dims=[int((Decimal(v)*ratio).quantize(Decimal(1),rounding=ROUND_HALF_UP)) for v in (w,h)]
 if not all(dims):raise ValueError('DIMENSIONS_ZERO')
 pads=[(size-v)//2 for v in dims];return dims+pads+[size-dims[0]-pads[0],size-dims[1]-pads[1]]
def wrap(text,measure,width):
 if not isinstance(text,str) or text=='' or ' '.join(text.split())!=text:raise ValueError('TEXT')
 words=text.split(' ');result=[];start=0
 while start<len(words):
  if ceil(measure(words[start]))>width:raise ValueError('WORD')
  end=start+1
  while end<len(words) and ceil(measure(' '.join(words[start:end+1])))<=width:end+=1
  result.append(' '.join(words[start:end]));start=end
 return result
def compile(text,font,reg):
 width,height=reg['canvas'];step=reg['line_advance'];lines=wrap(text,lambda t:font.getlength(t),width-2*reg['margin']);block=len(lines)*step
 if block>height-2*reg['margin']:raise ValueError('HEIGHT')
 top=(height-block)//2;rows=[]
 for number,line in enumerate(lines):
  measured=ceil(font.getlength(line));bounds=[int(v) for v in font.getbbox(line,anchor='lt')];left=(width-measured)//2;upper=top+number*step
  assert bounds[3]-bounds[1]<=step and left+bounds[0]>=reg['margin'] and left+bounds[2]<=width-reg['margin'] and upper+bounds[1]>=reg['margin'] and upper+bounds[3]<=height-reg['margin']
  rows.append({'text':line,'width':measured,'bbox':bounds,'x':left,'y':upper})
 return {'lines':rows,'block_height':block,'top':top,'exact_heading_reconstruction':' '.join(lines)==text}
