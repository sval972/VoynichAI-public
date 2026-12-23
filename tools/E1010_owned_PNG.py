import struct,binascii,zlib
def chunk(kind,data=b''):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',binascii.crc32(kind+data))
def make(color=0,bits=1,w=1,h=1,interlace=0,chunks=None):
 head=chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,bits,color,0,0,interlace))
 body=([chunk(b'PLTE',b'\0\0\0\xff\xff\xff')]if color==3 else[])+[chunk(b'IDAT',zlib.compress(b'\0\0\0\0\0'))]
 return b'\x89PNG\r\n\x1a\n'+head+b''.join(body if chunks is None else chunks)+chunk(b'IEND')
