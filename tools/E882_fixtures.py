class FakeVersion(tuple):
 def __new__(cls,data):
  value=tuple.__new__(cls,data['sequence'])
  for k,v in data['named'].items():
   if isinstance(v,dict) and v.get('kind')=='tuple':v=tuple(v['items'])
   elif isinstance(v,dict) and v.get('kind')=='unsupported':v=object()
   setattr(value,k,v)
  return value
def fake_provider(data):
 if data.get('unavailable'):return None
 def query():
  if data.get('raise'):raise OSError('SYNTHETIC_API_REFUSAL')
  return FakeVersion(data)
 return query
def good():return dict(sequence=[10,0,12345,2,''],named=dict(major=10,minor=0,build=12345,platform=2,service_pack='',platform_version={'kind':'tuple','items':[10,0,23456]},product_type=1,service_pack_major=0))
