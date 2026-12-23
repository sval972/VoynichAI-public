def known_current_mismatch(raw_name,path,declared_hash,declared_size,current_bytes,current_SHA256,exceptions):
 matches=[v for v in exceptions if v['raw_name']==raw_name and v['resolved_path']==path]
 if len(matches)!=1:raise ValueError('unregistered RECORD mismatch')
 expected=matches[0]
 if (declared_hash,declared_size,current_bytes,current_SHA256)!=(expected['declared_hash'],expected['declared_size'],expected['current_bytes'],expected['current_SHA256']):raise ValueError('known mismatch tuple changed')
 return 'KNOWN_RECORD_MISMATCH_CURRENT_BYTES_ONLY'
