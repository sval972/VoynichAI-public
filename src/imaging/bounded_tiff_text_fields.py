"""Strict text metadata view of selected declared TIFF tags, preserving exact bytes."""
from src.imaging.bounded_classic_tiff_directory import inspect_prefix
NAMES={270:'ImageDescription',271:'Make',272:'Model',285:'PageName',305:'Software',306:'DateTime',315:'Artist',316:'HostComputer',700:'XMP',33432:'Copyright'}
def selected_text(data):
    h=inspect_prefix(data);assert h['status']=='FIRST_DIRECTORY_METADATA_PARSED';order=h['byte_order'];limit=min(h['fields'].get('strip_offsets',[len(data)]));out=[]
    for i,e in enumerate(h['entries']):
        if e['tag'] not in NAMES:continue
        raw=bytes.fromhex(e['raw_entry_hex']);n=e['count'];kind=e['type'];record=dict(tag=e['tag'],name=NAMES[e['tag']],type=kind,count=n,raw_entry_hex=e['raw_entry_hex'])
        if kind not in ({1,2,7} if e['tag']==700 else {2}) or not 1<=n<=32768:record['status']='REFUSED_TEXT_TYPE_OR_BOUND';out.append(record);continue
        at=h['IFD_offset']+2+12*i+8 if n<=4 else int.from_bytes(raw[8:12],order);record['byte_offset']=at
        if at+n>min(len(data),limit) or at<8:record['status']='REFUSED_OUTSIDE_SAVED_METADATA_REGION';out.append(record);continue
        block=data[at:at+n];record['exact_field_hex']=block.hex();stripped=block.rstrip(b'\0');record['terminal_NUL_bytes']=len(block)-len(stripped)
        try:record.update(status='LITERAL_UTF8_TEXT_METADATA',text=stripped.decode('utf8'))
        except UnicodeDecodeError:record.update(status='REFUSED_NON_UTF8_LITERAL_RETAINED')
        out.append(record)
    return dict(status='SELECTED_LITERAL_METADATA_ONLY',fields=out,no_XML_or_script_execution=True,no_pixel_bytes_read=True)
