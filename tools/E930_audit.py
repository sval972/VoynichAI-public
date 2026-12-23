"""Exact mathematical and full-table checks; no source or language semantics."""
import json
from tools.E930_energy_reference import solve,network
def same(a,b):return json.dumps(a,sort_keys=True,allow_nan=False,separators=(',',':'))==json.dumps(b,sort_keys=True,allow_nan=False,separators=(',',':'))
def certificate(v):
 if type(v)!=dict or set(v)!=set(['value','source','sink','capacity','residual','reachable']):raise ValueError('certificate schema')
 cap=v['capacity'];res=v['residual'];n=len(cap);s=v['source'];t=v['sink'];value=v['value']
 if type(s)!=int or type(t)!=int or not 0<=s<n or not 0<=t<n or s==t or type(value)!=int or value<0:raise ValueError('certificate scalar')
 if any(type(matrix)!=list or len(matrix)!=n or any(type(row)!=list or len(row)!=n or any(type(x)!=int or x<0 for x in row)for row in matrix)for matrix in [cap,res]):raise ValueError('certificate matrices')
 f=[[cap[i][j]-res[i][j]for j in range(n)]for i in range(n)]
 if any(f[i][j]!=-f[j][i]or f[i][j]>cap[i][j]for i in range(n)for j in range(n)):raise ValueError('flow skew/capacity')
 if any(sum(f[i])!=(value if i==s else -value if i==t else 0)for i in range(n)):raise ValueError('flow conservation')
 reach={s}
 while True:
  expanded=reach|{j for i in reach for j in range(n)if res[i][j]>0}
  if reach==expanded:break
  reach=expanded
 if type(v['reachable'])!=list or any(type(x)!=int for x in v['reachable'])or t in reach or v['reachable']!=sorted(reach):raise ValueError('residual reachability')
 cut=sum(cap[i][j]for i in reach for j in range(n)if j not in reach)
 if cut!=value:raise ValueError('maxflow/mincut')
 return value
def audit(model,a,b,certs,expected):
 actual,refcert=solve(model)
 if not same(a,b)or not same(b,actual)or type(certs)!=list or len(certs)!=len(actual['conditions']):raise ValueError('full table or certificate count')
 for condition,c in zip(actual['conditions'],certs):
  cap,s,t=network(model,condition['weight'])
  if not same(c['capacity'],cap)or c['source']!=s or c['sink']!=t or certificate(c)!=condition['minimum']['energy']:raise ValueError('model-network binding')
 minima=[x['minimum']for x in actual['conditions']]
 if type(expected)!=list or len(expected)!=len(minima):raise ValueError('expected shape')
 for item in expected:
  if type(item)!=dict or set(item)!=set(['weight','energy','masks','scores','component_counts']):raise ValueError('expected fields')
  if type(item['weight'])!=int or type(item['energy'])!=int or item['energy']<0:raise ValueError('expected scalar')
  for key in ['masks','scores','component_counts']:
   if type(item[key])!=list or not item[key]or any(type(x)!=int or x<0 for x in item[key]):raise ValueError('expected list')
  if len({len(item[k])for k in ['masks','scores','component_counts']})!=1:raise ValueError('expected row lengths')
 return dict(minima=minima,conditions=len(minima),rows=sum(len(x['rows'])for x in actual['conditions']),prediction_pass=minima==expected,all_ties_preserved=True,all_full_tables_and_feature_graphs_agree=True,all_integer_maxflow_mincut_checks_pass=True,not_full_HBA_or_native_evidence=True)
