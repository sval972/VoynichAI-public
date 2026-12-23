import zlib,json,hashlib
from tools import E1039_io as io
def rows(path,receipt,p,allow_partial=False):
 keys={'status','rows','decoded_bytes','decoded_SHA256','compressed_bytes','compressed_SHA256'};assert type(receipt)is dict and set(receipt)==keys and receipt['status']in (['COMPLETE','INCOMPLETE_SOURCE_PARSE']if allow_partial else['COMPLETE'])
 for key in ['rows','decoded_bytes','compressed_bytes']:assert type(receipt[key])is int and receipt[key]>=0
 assert receipt['rows']<=p['record_cap']and receipt['decoded_bytes']<=p['ledger_logical_cap']and receipt['compressed_bytes']<=p['ledger_compressed_cap']and io.local(path).stat().st_size==receipt['compressed_bytes']and io.sha(path)==receipt['compressed_SHA256']
 decoder=zlib.decompressobj(31);digest=hashlib.sha256();total=count=0;pending=b''
 with io.local(path).open('rb')as f:
  while True:
   chunk=f.read(65536)
   if not chunk:break
   if decoder.eof:raise ValueError('trailing_or_second_gzip_member')
   while chunk:
    decoded=decoder.decompress(chunk,2**20);chunk=decoder.unconsumed_tail
    if decoder.unused_data:raise ValueError('trailing_or_second_gzip_member')
    total+=len(decoded);digest.update(decoded)
    if total>p['ledger_logical_cap']:raise ValueError('decoded_ledger_cap')
    pending+=decoded
    while b'\n'in pending:
     line,pending=pending.split(b'\n',1);line+=b'\n'
     if len(line)>p['record_logical_cap']:raise ValueError('record_container_cap')
     row=json.loads(line);assert io.canonical(row)==line;count+=1
     if count>p['record_cap']:raise ValueError('row_container_cap')
     yield row
    if len(pending)>p['record_logical_cap']:raise ValueError('unfinished_record_cap')
 assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and not pending and total==receipt['decoded_bytes']and count==receipt['rows']and digest.hexdigest()==receipt['decoded_SHA256']
