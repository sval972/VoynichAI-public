"""Small uncompressed classic TIFF fixtures, no Pillow encoder or native bytes."""
import struct


def make(frames):
    result=b'II'+struct.pack('<HI',42,8);offset=8
    for index,frame in enumerate(frames):
        w,h=frame['width'],frame['height'];pixels=frame.get('pixels',bytes((y*w+x)%256 for y in range(h) for x in range(w)));tags=[(256,4,w),(257,4,h),(258,3,8),(259,3,1),(262,3,1),(273,4,0),(277,3,1),(278,4,h),(279,4,len(pixels)),(284,3,1)]
        if frame.get('orientation') is not None:tags.append((274,3,frame['orientation']))
        if frame.get('subfile_type') is not None:tags.append((254,4,frame['subfile_type']))
        tags.sort();dataoffset=offset+2+12*len(tags)+4;tags=[(tag,kind,dataoffset if tag==273 else value) for tag,kind,value in tags];block=struct.pack('<H',len(tags))
        for tag,kind,value in tags:block+=struct.pack('<HHI',tag,kind,1)+(struct.pack('<I',value) if kind==4 else struct.pack('<HH',value,0))
        nextoffset=dataoffset+len(pixels) if index<len(frames)-1 else 0;block+=struct.pack('<I',nextoffset)+pixels;result+=block;offset=nextoffset
    return result
