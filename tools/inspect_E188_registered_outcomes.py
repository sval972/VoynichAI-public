import json
s=json.load(open('results/E188/v1/summary.json',encoding='utf-8'))
for view,z in s['views'].items():
 if z['calculation_alias']:continue
 for scope,a in z['scopes'].items():
  for k,c in a['contrasts'].items():print(view,scope,k,c['observed'],c['exact_mean']['value'],c['observed_minus_exact_mean'],s['tests'][z['canonical_sha256']+'|'+scope+'|'+k])
