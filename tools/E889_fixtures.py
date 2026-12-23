import copy,hashlib
from tools import E889_io as io
def make(folder,variant='good'):
 io.local(folder).mkdir();data=b'SYNTHETIC_OPAQUE_BYTES_NOT_A_FONT\x00\xff';path=folder+'/source.bin';io.local(path).open('xb').write(data);reg=copy.deepcopy(io.read(io.REG));reg['font_source']=dict(path=str(io.local(path)),bytes=len(data),SHA256=hashlib.sha256(data).hexdigest());reg.update(raw_copy=folder+'/raw/copy.bin',source_byte_cap=1024)
 if variant=='missing_source':io.local(path).rename(io.local(folder+'/preserved_missing_source.bin'))
 elif variant=='wrong_size':reg['font_source']['bytes']+=1
 elif variant=='wrong_hash':reg['font_source']['SHA256']='0'*64
 elif variant=='cap':reg['source_byte_cap']=4
 return dict(reg=reg,SYNTHETIC_NO_FONT_DATA_OR_PARSER=True)
