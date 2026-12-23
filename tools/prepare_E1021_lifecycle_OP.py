from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E1020_lifecycle.py').read_text().split('def close():')[0].replace('E1020','E1021');start=s.index('def public(');end=s.index('def exact_return(')
s=s[:start]+'''def public(a):
 p=a['projection'];view=None if p is None else {k:v for k,v in p.items() if k not in ['window','prediction_pass']}
 return dict(P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],complete_ledgers_identical=a['complete_ledgers_identical'],assessment=a.get('assessment'),projection=view,frame=a['frame'])
def render(a):
 raw=('E1021 proposed grouping-annotation documentary assessment; one semantic observer.\\n'+json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\\nSource assertions are not annotation/physical/native truth; no data or linked page admission.\\n').encode('ascii')
 if not 0<len(raw)<=4096:raise ValueError('whole aggregate cap; no rerender')
 return raw
'''+s[end:]
(R/'tools/E1021_lifecycle.py').open('x',encoding='utf8',newline='\n').write(s)
items=[('freeze_E1021','tools.E1021_lifecycle','freeze'),('issue_E1021_launch','tools.E1021_lifecycle','launch'),('prepare_E1021_reading','tools.E1021_lifecycle','prepare'),('record_E1021_reading','tools.E1021_lifecycle','record'),('prepare_E1021_source_view','tools.E1021_source_view','prepare'),('record_E1021_source_view','tools.E1021_source_view','record'),('final_E1021','tools.E1021_finish','final'),('close_E1021','tools.E1021_finish','close')]
for name,module,func in items:(R/'tools'/(name+'.py')).open('x',encoding='utf8',newline='\n').write('from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom '+module+' import '+func+'\n'+func+'()\n')
print('E1021 source/assessment/final/aggregate scoped wrappers prepared; no actual source call.')
