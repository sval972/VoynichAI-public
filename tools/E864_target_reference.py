def order():
 result=[('cp312','cp312','win_amd64'),('cp312','abi3','win_amd64'),('cp312','none','win_amd64')]
 result.extend(('cp3'+str(minor),'abi3','win_amd64') for minor in range(11,1,-1))
 py=['py312','py3']+['py3'+str(minor) for minor in range(11,-1,-1)]
 result.extend((v,'none','win_amd64') for v in py)
 result.append(('cp312','none','any'))
 result.extend((v,'none','any') for v in py)
 assert len(result)==len(set(result))==42
 return result
