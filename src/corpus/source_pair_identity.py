"""Exact documentary source joins and bounded recipes; no text/glyph statistics."""
from pathlib import PurePosixPath
from fractions import Fraction
from xml.parsers import expat

def catalogue_rows(data):
 if not isinstance(data,bytes):raise ValueError('raw catalogue bytes required')
 lines=data.splitlines(keepends=True)
 if not lines:raise ValueError('empty catalogue')
 header=lines[0].rstrip(b'\r\n').decode('utf-8').split('\t')
 if len(set(header))!=len(header) or 'filename' not in header:raise ValueError('unique headers with filename required')
 rows=[];offset=len(lines[0])
 for index,line in enumerate(lines[1:],2):
  start=offset;offset+=len(line)
  if not line.rstrip(b'\r\n'):continue
  values=line.rstrip(b'\r\n').decode('utf-8').split('\t')
  if len(values)!=len(header):raise ValueError('column count mismatch')
  rows.append(dict(line_number=index,byte_start=start,byte_end=offset,raw_row_utf8=line.decode('utf-8'),fields=dict(zip(header,values)),values=values))
 return dict(raw_header_utf8=lines[0].decode('utf-8'),headers=header,rows=rows)

def one_exact(rows,key,value):
 matches=[r for r in rows if r.get(key)==value]
 if len(matches)!=1:raise ValueError('exact join requires one match')
 return matches[0]

def header_metadata(data):
 parser=expat.ParserCreate(namespace_separator='|');filenames=[];units=[];pages=[];capture=None;chunks=[]
 def forbid(*args):raise ValueError('DTD/entities prohibited')
 parser.StartDoctypeDeclHandler=forbid;parser.ExternalEntityRefHandler=forbid
 def start(name,attrs):
  nonlocal capture,chunks
  local=name.rsplit('|',1)[-1]
  if local in ('fileName','MeasurementUnit'):
   if capture is not None:raise ValueError('nested metadata field')
   capture=local;chunks=[]
  if local=='Page':pages.append(dict(attrs))
 def char(s):
  if capture is not None:chunks.append(s)
 def end(name):
  nonlocal capture,chunks
  local=name.rsplit('|',1)[-1]
  if local==capture:
   (filenames if local=='fileName' else units).append(''.join(chunks));capture=None;chunks=[]
 parser.StartElementHandler=start;parser.CharacterDataHandler=char;parser.EndElementHandler=end;parser.Parse(data,True)
 if len(filenames)!=1 or len(units)!=1 or len(pages)!=1:raise ValueError('one filename/unit/Page required')
 page=pages[0];w=Fraction(page['WIDTH']);h=Fraction(page['HEIGHT'])
 if w<=0 or h<=0:raise ValueError('positive source dimensions required')
 return dict(filename_raw=filenames[0],filename_for_join=filenames[0].strip(),unit_raw=units[0],unit_for_comparison=units[0].strip(),page_attributes=page,width_fraction=str(w),height_fraction=str(h),metadata_whitespace_trimmed_for_comparison=True)

def image_recipe(entry,archive_total):
 name=entry['path'];p=PurePosixPath(name)
 if p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name or not name.startswith('BiblIA_dataset/') or p.suffix!='.jpg':raise ValueError('unsafe/unexpected member path')
 if entry['flags']&1 or entry['method'] not in (0,8):raise ValueError('unsupported/encrypted member')
 for key in ('offset','compressed_bytes','bytes','crc32'):
  if not isinstance(entry[key],int) or entry[key]<0:raise ValueError('invalid integer metadata')
 if not 0<entry['compressed_bytes']<10000000 or not 0<entry['bytes']<20000000 or not 0<=entry['crc32']<2**32:raise ValueError('member cap exceeded')
 name_bytes=name.encode('utf-8' if entry['flags']&2048 else 'cp437');max_payload=entry['compressed_bytes']+len(name_bytes)+65535
 if max_payload>=10000000 or entry['offset']+30+max_payload>archive_total:raise ValueError('bounded payload exceeds archive/cap')
 return dict(entry=dict(entry),archive_total_bytes=archive_total,url='https://zenodo.org/records/5167263/files/BiblIA_dataset.zip?download=1',header_range=[entry['offset'],entry['offset']+29],expected_local_name_bytes=len(name_bytes),max_extra_bytes=65535,max_payload_bytes=max_payload,payload_range_requires_checked_local_header=True,source_image_bytes=entry['bytes'],source_crc32=entry['crc32'],full_archive_download_permitted=False)
