from tools.E868_inputs import canonical,digest,validate

def inspect(data,tooling):
 Requirement,SpecifierSet,Version=tooling;validate(data);registry=data['registry'];env=data['environment'];target=Version(env['python_full_version']);nodes={};edges=[];issues=[];queue=list(data['seeds']);visited=set();rows=0
 def choose(name):
  group=[r for r in registry if r['name']==name]
  if not group:return None,'MISSING_SELECTED_REGISTRY'
  tier=min(r['tier'] for r in group);first=[r for r in group if r['tier']==tier]
  return (first[0],None) if len(first)==1 else (None,'AMBIGUOUS_FIRST_TIER')
 while queue:
  name=canonical(queue.pop(0))
  if name in visited:continue
  visited.add(name)
  if len(visited)>64:raise ValueError('reachable node cap')
  row,missing=choose(name)
  if missing:issues.append(dict(origin=name,index=None,dependency=name,code=missing,selected_version=None,specifiers=[]));continue
  h=row['headers'];python=h['Requires-Python'];nodeissues=[];parsed_version=None
  try:parsed_version=str(Version(row['version']))
  except ValueError:nodeissues.append('INVALID_SELECTED_VERSION')
  if len(h['Name'])!=1:nodeissues.append('METADATA_IDENTITY_MISMATCH')
  elif canonical(h['Name'][0])!=name or h['Version']!=[row['version']]:nodeissues.append('METADATA_IDENTITY_MISMATCH')
  python_status='NO_DECLARED_REQUIRES_PYTHON';python_ok=True
  if len(python)>1:python_status='MULTIPLE_REQUIRES_PYTHON';python_ok=False
  elif python:
   try:python_ok=SpecifierSet(python[0]).contains(target,prereleases=True);python_status='SATISFIED' if python_ok else 'INCOMPATIBLE_REQUIRES_PYTHON'
   except ValueError:python_status='INVALID_REQUIRES_PYTHON';python_ok=False
  if not python_ok:nodeissues.append(python_status)
  for code in nodeissues:issues.append(dict(origin=name,index=None,dependency=name,code=code,selected_version=row['version'],specifiers=[]))
  active=0;inactive=0
  for index,literal in enumerate(h['Requires-Dist']):
   rows+=1
   if rows>2048:raise ValueError('requirement row cap')
   edge=dict(origin=name,index=index,literal_requirement=literal,literal_SHA256=digest(literal),dependency=None,specifiers=[],extras=[],URL_present=False,marker_applicable=None,selected_version=None,issues=[])
   try:req=Requirement(literal)
   except ValueError:edge['issues']=['INVALID_REQUIREMENT'];edges.append(edge);issues.append(dict(origin=name,index=index,dependency=None,code='INVALID_REQUIREMENT',selected_version=None,specifiers=[]));continue
   dep=canonical(req.name);specs=sorted([s.operator,s.version] for s in req.specifier);extras=sorted(canonical(x) for x in req.extras);edge.update(dependency=dep,specifiers=specs,extras=extras,URL_present=req.url is not None)
   try:applies=req.marker is None or req.marker.evaluate(environment=dict(env))
   except (ValueError,KeyError):edge['issues']=['MARKER_EVALUATION_NOT_READY'];applies=None
   edge['marker_applicable']=applies
   if applies is False:inactive+=1
   elif applies is True:
    active+=1;queue.append(dep);selected,error=choose(dep)
    if req.url is not None:edge['issues'].append('UNSUPPORTED_ACTIVE_URL')
    if extras:edge['issues'].append('UNSUPPORTED_ACTIVE_EXTRAS')
    if error:edge['issues'].append(error)
    else:
     edge['selected_version']=selected['version']
     try:
      if not req.specifier.contains(Version(selected['version']),prereleases=True):edge['issues'].append('INCOMPATIBLE_SELECTED_VERSION')
     except ValueError:edge['issues'].append('INVALID_SELECTED_VERSION')
   for code in edge['issues']:issues.append(dict(origin=name,index=index,dependency=dep,code=code,selected_version=edge['selected_version'],specifiers=specs))
   edge['issues'].sort();edges.append(edge)
  nodes[name]=dict(name=name,version=row['version'],parsed_version=parsed_version,tier=row['tier'],kind=row['kind'],source=row['source'],source_SHA256=row['source_SHA256'],header_presence=row['presence'],requires_python_literal=python,requires_python_status=python_status,requires_python_satisfied=python_ok,requirement_rows=len(h['Requires-Dist']),active_requirements=active,inactive_requirements=inactive,node_issues=sorted(nodeissues))
 order=lambda x:(x['origin'],-1 if x['index']is None else x['index'],str(x['dependency']),x['code'])
 return dict(input_SHA256=digest(data),target_environment=env,nodes=[nodes[n] for n in sorted(nodes)],edges=sorted(edges,key=lambda e:(e['origin'],e['index'])),issues=sorted(issues,key=order),reachable_names=sorted(visited),requirement_rows=rows,closure_complete=not issues,metadata_only_no_runtime_proof=True,no_replacement_E867_header_dump=True)
