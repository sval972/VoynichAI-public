"""Source/crop integrity helpers; no writing semantics or target recognition."""
import struct,zlib,hashlib
from PIL import Image
import numpy as np
from src.imaging.approved_page_extraction import extract_page
def validate(c):
 if type(c)is not dict or set(c)!=set(['source','source_SHA256','source_bytes','source_dimensions','source_format','envelope','view_dimensions','view_path']):raise ValueError('pixel case')
 for key in ['source_dimensions','view_dimensions']:
  if type(c[key])is not list or len(c[key])!=2 or any(type(n)is not int or n<1 for n in c[key]):raise ValueError('dimensions')
 w,h=c['source_dimensions'];r=c['envelope']
 if w*h>12000000 or type(r)is not list or len(r)!=4 or any(type(x)is not int for x in r)or not(0<=r[0]<r[2]<=w and 0<=r[1]<r[3]<=h)or [r[2]-r[0],r[3]-r[1]]!=c['view_dimensions']:raise ValueError('rectangle')
 if type(c['source_bytes'])is not int or not 0<c['source_bytes']<=4*2**20 or type(c['source_SHA256'])is not str or len(c['source_SHA256'])!=64 or any(x not in '0123456789abcdef'for x in c['source_SHA256'])or c['source_format']not in ['JPEG','PNG']or any(type(c[k])is not str for k in ['source','view_path'])or c['source']==c['view_path']:raise ValueError('source contract')
def png(b,expected):
 if type(b)is not bytes or len(b)>32*2**20 or b[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('PNGsignature/cap')
 cursor=8;names=[];idat=False
 while cursor<len(b):
  if cursor+12>len(b):raise ValueError('PNGchunk EOF')
  size=struct.unpack('>I',b[cursor:cursor+4])[0];kind=b[cursor+4:cursor+8];end=cursor+12+size
  if end>len(b)or size>32*2**20:raise ValueError('PNGchunk length')
  payload=b[cursor+8:cursor+8+size];crc=struct.unpack('>I',b[cursor+8+size:end])[0]
  if zlib.crc32(kind+payload)&0xffffffff!=crc:raise ValueError('PNGCRC')
  if kind==b'IHDR':
   if names or size!=13:raise ValueError('IHDRorder')
   w,h,depth,color,compression,filtering,interlace=struct.unpack('>IIBBBBB',payload)
   if [w,h]!=expected or [depth,color,compression,filtering,interlace]!=[8,2,0,0,0]:raise ValueError('IHDR')
  elif kind==b'IDAT':
   if not names or names[0]!='IHDR'or names[-1]not in ['IHDR','IDAT']:raise ValueError('IDATorder')
   idat=True
  elif kind==b'IEND':
   if size or not idat or end!=len(b):raise ValueError('IEND')
  else:raise ValueError('Unexpected ancillary or critical chunk')
  names.append(kind.decode('ascii'));cursor=end
 if not names or names[-1]!='IEND':raise ValueError('missingIEND')
 return dict(bytes=len(b),SHA256=hashlib.sha256(b).hexdigest(),dimensions=expected,plain_RGB8_only=True,chunk_count=len(names))
def produce(source,dest,c):
 validate(c)
 with Image.open(source)as im:
  if im.format!=c['source_format']or im.mode!='RGB'or list(im.size)!=c['source_dimensions']:raise ValueError('source decoder identity')
  im.load();source_pixels=hashlib.sha256(im.tobytes()).hexdigest();crop=extract_page(im,c['envelope']);pixels=crop.tobytes()
 # Reconstitute exact RGB samples; carry no EXIF/ICC/thumbnail from the raw source.
 plain=Image.frombytes('RGB',tuple(c['view_dimensions']),pixels)
 with open(dest,'xb')as f:plain.save(f,format='PNG',compress_level=6)
 check=png(open(dest,'rb').read(),c['view_dimensions'])
 return dict(source_pixel_SHA256=source_pixels,crop_pixel_SHA256=hashlib.sha256(pixels).hexdigest(),source_dimensions=c['source_dimensions'],view_dimensions=c['view_dimensions'],envelope=c['envelope'],source_RGB_bytes=c['source_dimensions'][0]*c['source_dimensions'][1]*3,crop_RGB_bytes=len(pixels),PNG=check,source_metadata_retained_in_raw_not_PNG=True,numerical_RGB_unchanged=True,EXIF_transpose=False,color_profile_conversion=False)
def verify(source,dest,c):
 validate(c)
 with Image.open(source)as im:
  if im.format!=c['source_format']or im.mode!='RGB'or list(im.size)!=c['source_dimensions']:raise ValueError('source')
  im.load();array=np.array(im,dtype=np.uint8)
 x0,y0,x1,y1=c['envelope'];expected=array[y0:y1,x0:x1,:]
 with Image.open(dest)as im:
  if im.format!='PNG'or im.mode!='RGB'or list(im.size)!=c['view_dimensions']or im.info:raise ValueError('derived PNG')
  im.load();actual=np.array(im,dtype=np.uint8)
 if not np.array_equal(expected,actual):raise ValueError('wholecrop pixel mismatch')
 check=png(open(dest,'rb').read(),c['view_dimensions'])
 return dict(source_pixel_SHA256=hashlib.sha256(array.tobytes()).hexdigest(),crop_pixel_SHA256=hashlib.sha256(actual.tobytes()).hexdigest(),source_dimensions=c['source_dimensions'],view_dimensions=c['view_dimensions'],envelope=c['envelope'],source_RGB_bytes=int(array.size),crop_RGB_bytes=int(actual.size),PNG=check,source_metadata_retained_in_raw_not_PNG=True,numerical_RGB_unchanged=True,EXIF_transpose=False,color_profile_conversion=False)
