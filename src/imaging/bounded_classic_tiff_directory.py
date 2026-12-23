"""Read one classic-TIFF directory from saved prefix bytes, never decode pixels."""
import struct
TAGS={256:'width',257:'height',258:'bits_per_sample',259:'compression',262:'photometric',273:'strip_offsets',274:'orientation',277:'samples_per_pixel',278:'rows_per_strip',279:'strip_byte_counts',284:'planar_configuration',317:'predictor',330:'sub_IFDs',339:'sample_format'}
def inspect_prefix(data,max_entries=256,max_values=4096):
    if type(data) is not bytes or not 8<=len(data)<=1048576:raise ValueError('Bounded byte prefix required')
    if data[:2] not in {b'II',b'MM'}:raise ValueError('Not TIFF endian marker')
    endian='<' if data[:2]==b'II' else '>'
    if struct.unpack_from(endian+'H',data,2)[0]!=42:raise ValueError('Only classic TIFF accepted')
    offset=struct.unpack_from(endian+'I',data,4)[0]
    if offset<8 or offset+2>len(data):return dict(status='NEEDS_MORE_METADATA_BYTES',IFD_offset=offset,prefix_bytes=len(data),fields={})
    count=struct.unpack_from(endian+'H',data,offset)[0]
    if count>max_entries:raise ValueError('Directory entry bound')
    end=offset+2+12*count+4
    if end>len(data):return dict(status='NEEDS_MORE_METADATA_BYTES',IFD_offset=offset,directory_end=end,prefix_bytes=len(data),fields={})
    fields={};entries=[];seen=set();missing=[]
    for i in range(count):
        start=offset+2+12*i;tag,kind,n,value=struct.unpack_from(endian+'HHII',data,start)
        if tag in seen:raise ValueError('Duplicate TIFF tag')
        seen.add(tag);entry=dict(tag=tag,type=kind,count=n,raw_entry_hex=data[start:start+12].hex());entries.append(entry)
        if tag not in TAGS:continue
        if kind not in {1,3,4} or not 1<=n<=max_values:raise ValueError('Unsupported/bounded selected scalar vector')
        width={1:1,3:2,4:4}[kind];size=width*n;at=start+8 if size<=4 else value
        if at<0 or at+size>len(data):missing.append(dict(tag=tag,offset=at,bytes=size));continue
        values=list(struct.unpack_from(endian+str(n)+{1:'B',3:'H',4:'I'}[kind],data,at));entry['values']=values;fields[TAGS[tag]]=values
    return dict(status='NEEDS_MORE_METADATA_BYTES' if missing else 'FIRST_DIRECTORY_METADATA_PARSED',byte_order='little' if endian=='<' else 'big',IFD_offset=offset,entry_count=count,next_IFD_offset=struct.unpack_from(endian+'I',data,end-4)[0],fields=fields,entries=entries,missing_selected_vectors=missing,prefix_bytes=len(data),no_pixels_decoded=True,other_IFDs_not_followed=True)
