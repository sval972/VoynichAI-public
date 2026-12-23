import json
def text(a):
 s=json.dumps(dict(scope='E899',P0=a['P0'],evaluation=a['evaluation'],limits='Catalogue assertions only; no book/frame/caption/taxon/model/native admission. Prior scopes closed. All witnesses and source order preserved.'),ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n'
 if len(s)>32000:raise ValueError('projection cap; no shortened replacement')
 return s
