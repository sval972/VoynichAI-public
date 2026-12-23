from pathlib import Path
from tools.E861_inventory_contract import R,BUNDLED,file_identity
import base64,re

def contained(site,name):
 if not isinstance(name,str) or not name or ':'in name or name.startswith(('/','\\')) or '\x00'in name:raise ValueError('unsafe installed Windows RECORD filename')
 p=(Path(site)/name).resolve()
 if not (p.is_relative_to(R) or p.is_relative_to(BUNDLED)):raise ValueError('outside project/selected bundled runtime')
 return p

def declared(encoded,size,actual_size,digest,is_record=False):
 if size and (not re.fullmatch('[0-9]+',size) or int(size)!=actual_size):raise ValueError('RECORD size mismatch')
 if encoded:
  if not encoded.startswith('sha256='):raise ValueError('unsupported RECORD hash')
  expected=base64.urlsafe_b64encode(bytes.fromhex(digest)).rstrip(b'=').decode('ascii')
  if encoded[7:]!=expected:raise ValueError('RECORD SHA256 mismatch')
  return 'PRESENT_DECLARED_SHA256_MATCH'
 return 'RECORD_SELF_HASH_NOT_DECLARED' if is_record else 'UNKNOWN_CURRENT_BYTES_ONLY_DECLARED_CHECKSUM_MISSING'
