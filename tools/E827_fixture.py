"""Synthetic images only; generator truth is fixed before historical data."""
def build(path,mode):
 from pypdf import PdfWriter
 from pypdf.generic import DictionaryObject,NameObject,NumberObject,FloatObject,ArrayObject,DecodedStreamObject
 w=PdfWriter()
 for _ in range(105):w.add_blank_page(width=500,height=700)
 def image(width,height):
  s=DecodedStreamObject();s.set_data(b'\x11'*(width*height*3));s.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Image'),NameObject('/Width'):NumberObject(width),NameObject('/Height'):NumberObject(height),NameObject('/BitsPerComponent'):NumberObject(8),NameObject('/ColorSpace'):NameObject('/DeviceRGB')});return w._add_object(s)
 first=image(100,100);second=image(600,300);unused=image(7,9)
 for page_id,img,content in [(16,first,b'q 72 0 0 72 5 7 cm /Used Do Q'),(31,second,b'q 144 0 0 72 10 20 cm /Used Do Q')]:
  page=w.pages[page_id-1];xobjects=DictionaryObject({NameObject('/Used'):img,NameObject('/Unused'):unused})
  if mode=='unsupported' and page_id==16:content=b'q 0 0 0 72 5 7 cm /Used Do Q'
  if mode=='nested' and page_id==16:
   form=DecodedStreamObject();form.set_data(b'q 18 0 0 12 5 7 cm /Used Do /Used Do Q');form.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Form'),NameObject('/BBox'):ArrayObject([NumberObject(x) for x in [0,0,100,100]]),NameObject('/Matrix'):ArrayObject([FloatObject(x) for x in [0,2,-3,0,11,13]]),NameObject('/Resources'):DictionaryObject({NameObject('/XObject'):xobjects})})
   ref=w._add_object(form);xobjects=DictionaryObject({NameObject('/F'):ref,NameObject('/Direct'):first,NameObject('/Unused'):unused});content=b'q 2 0 0 1 17 19 cm /F Do /Direct Do Q'
  if mode=='nested' and page_id==31:page.rotate(90)
  page[NameObject('/Resources')]=DictionaryObject({NameObject('/XObject'):xobjects});stream=DecodedStreamObject();stream.set_data(content);page[NameObject('/Contents')]=w._add_object(stream)
 with path.open('xb') as f:w.write(f)
 return dict(SYNTHETIC=True,mode=mode,pages=105,selected=[16,31],object_ids=dict(first=first.idnum,second=second.idnum,unused=unused.idnum),expected_PPI=([[200,100],[200,100],[3600,7200],[300,300]] if mode=='nested' else [] if mode=='unsupported' else [[100,100],[300,300]]))
