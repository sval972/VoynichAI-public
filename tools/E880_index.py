import json,hashlib
def merge_current(base,supplement,expected_count,expected_digest):
 keys=[f['path'].casefold() for f in base];other=[f['path'].casefold() for f in supplement];assert len(set(keys))==len(keys) and len(set(other))==len(other) and not set(keys).intersection(other)
 merged=list(base)+[{k:f[k] for k in ['path','bytes','SHA256']} for f in supplement]
 for f in merged:assert type(f['path'])is str and type(f['bytes'])is int and f['bytes']>=0 and type(f['SHA256'])is str and len(f['SHA256'])==64 and all(c in '0123456789abcdef' for c in f['SHA256'])
 digest=hashlib.sha256(json.dumps(merged,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest();assert len(merged)==expected_count and digest==expected_digest;return merged
