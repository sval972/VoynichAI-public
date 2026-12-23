from pathlib import Path
import sys,binascii,random,struct,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as io
from tools.E1010_PNG_A import inspect as A
from tools.E1010_PNG_B import inspect as B
from tools.E1010_document_A import inspect as DA
from tools.E1010_document_B import inspect as DB
from tools.E1010_crc_B import crc32
from tools.E1010_owned_PNG import make,chunk
root=io.BASE+'/qualification/formats';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def png(name,raw,expected):
 io.local(root+'/'+name+'.bin').open('xb').write(raw);a=A(raw);b=B(raw);assert a==b and a['prediction_pass']is expected,name;assert a['no_IDAT_or_pixel_decode'];cases.append(name)
for color,bits in [(0,1),(0,8),(0,16),(2,8),(2,16),(3,1),(4,8),(6,8),(6,16)]:png('valid_'+str(color)+'_'+str(bits),make(color,bits),True)
png('interlaced_structure_only',make(interlace=1),True);png('dimension_exact',make(w=4096,h=4096),True);png('dimension_bounded',make(w=4097),None);png('dimension_zero',make(h=0),False)
png('ancillary',make(chunks=[chunk(b'tEXt',b'Owned'),chunk(b'IDAT',b'not decoded')]),True)
png('critical_unsupported',make(chunks=[chunk(b'ABCD'),chunk(b'IDAT',b'x')]),None)
png('CRC',make()[:-1]+bytes([make()[-1]^1]),False);png('truncated',make()[:-1],False);png('tail',make()+b'x',False);png('signature',b'NOTPNG'+make()[6:],False)
png('IHDR_repeat',make(chunks=[chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,1,0,0,0,0)),chunk(b'IDAT',b'x')]),False)
png('missing_IDAT',make(chunks=[]),False);png('noncontiguous_IDAT',make(chunks=[chunk(b'IDAT',b'x'),chunk(b'tEXt',b'y'),chunk(b'IDAT',b'z')]),False)
png('missing_palette',make(3,1,chunks=[chunk(b'IDAT',b'x')]),False);png('palette_forbidden',make(chunks=[chunk(b'PLTE',b'\0\0\0'),chunk(b'IDAT',b'x')]),False)
png('reserved_chunk_bit',make(chunks=[chunk(b'tExt',b'x'),chunk(b'IDAT',b'x')]),False);png('raw_cap',b'X'*65537,None)
rng=random.Random(1010);crc_cases=0
for n in list(range(65))+[255,1024,4096]:
 raw=bytes(rng.randrange(256)for _ in range(n));assert crc32(raw)==binascii.crc32(raw);crc_cases+=1
assert crc32(b'123456789')==0xcbf43926
docs=[]
for name,raw,eligible in [('plain',b'Owned\n',True),('line_endings',b'A\r\nB\rC\n\tD',True),('exactcap',b'X'*3072,True),('overcap',b'X'*3073,None),('empty',b'',None),('NUL_byte',b'X\0Y',None),('ESC_byte',b'\x1b',None),('nonASCII',b'\xff',None),('BOM',b'\xef\xbb\xbfX',None)]:
 a=DA(raw);b=DB(raw);assert a==b and a['eligible']is eligible,name
 if eligible:assert a['ASCII_document'].encode('ascii')==raw
 else:assert a['ASCII_document']is None and a['raw_line_endings']is None
 docs.append(name)
paths=['tools/E1010_PNG_A.py','tools/E1010_PNG_B.py','tools/E1010_document_A.py','tools/E1010_document_B.py','tools/E1010_crc_B.py','tools/E1010_owned_PNG.py','tools/qualify_E1010_formats_OP.py']
io.write(io.BASE+'/format_qualification.json',dict(utc=io.now(),status='PASS',PNG_cases=cases,CRC_cases=crc_cases+1,document_cases=docs,no_actual_member_or_pixel_decode=True,bindings={p:io.sha(p)for p in paths}));print('E1010 PNGstructure/independent CRC/full-document bound qualifiers PASS',len(cases),crc_cases+1,len(docs))
