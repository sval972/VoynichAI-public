from tools.E864_tooling import parser

def producer_order():
 parser()
 from packaging.tags import cpython_tags,compatible_tags
 result=[];seen=set()
 for t in list(cpython_tags(python_version=(3,12),abis=['cp312'],platforms=['win_amd64']))+list(compatible_tags(python_version=(3,12),interpreter='cp312',platforms=['win_amd64'])):
  triple=(t.interpreter,t.abi,t.platform)
  if triple not in seen:seen.add(triple);result.append(triple)
 if len(result)!=42:raise ValueError('explicit target list count')
 return result
