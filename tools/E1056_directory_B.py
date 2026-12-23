"""MuPDF embedded-name metadata APIs only; no page/attachment payload API."""
def inspect(path,spec):
 import pymupdf
 with pymupdf.open(path)as doc:
  if not doc.is_pdf or doc.is_encrypted or doc.is_repaired:raise ValueError('PDF/encryption/repair contract')
  count=doc.embfile_count();names=doc.embfile_names()
  if type(count)is not int or not 0<=count<=spec['entry_cap']or type(names)is not list or len(names)!=count:raise ValueError('complete name count contract')
  common=[];seen=set()
  for text in names:
   if type(text)is not str or not 1<=len(text)<=spec['key_char_cap']:raise ValueError('name type/length')
   for c in text:
    if ord(c)<32 or ord(c)>126:raise ValueError('printable ASCII key')
   if text in seen:raise ValueError('duplicate name')
   seen.add(text);common.append(dict(ordinal=len(common),key=text))
 return dict(common=dict(entries=common,named_entry_count=count,zero_named_entries=count==0),engine_witness=dict(engine='MuPDF',automatic_repair_flag=False,attachment_get_calls=0,page_API_calls=0,PDF_key_raw_bytes_NOT_INDEPENDENTLY_EXPOSED=True))
