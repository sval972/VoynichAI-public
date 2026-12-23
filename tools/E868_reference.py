from tools.E868_inputs import canonical,digest,validate

def inspect(data,tooling):
 Requirement,SpecifierSet,Version=tooling;validate(data);env=data['environment'];chosen={};ambiguities=set();tiers={}
 for row in data['registry']:
  name=row['name'];tier=row['tier']
  if name not in tiers or tier<tiers[name]:tiers[name]=tier;chosen[name]=row;ambiguities.discard(name)
  elif tier==tiers[name]:ambiguities.add(name)
 def selection(name):
  if name not in chosen:return None,'MISSING_SELECTED_REGISTRY'
  if name in ambiguities:return None,'AMBIGUOUS_FIRST_TIER'
  return chosen[name],None
 pending=set(map(canonical,data['seeds']));done=set();output_nodes=[];output_edges=[];problems=[];count=0
 while pending:
  name=min(pending);pending.remove(name)
  if name in done:continue
  done.add(name)
  if len(done)>64:raise ValueError('reachable node cap')
  row,error=selection(name)
  if error:problems.append({'origin':name,'index':None,'dependency':name,'code':error,'selected_version':None,'specifiers':[]});continue
  headers=row['headers'];node_problems=[];normalized=None
  try:normalized=str(Version(row['version']))
  except ValueError:node_problems.append('INVALID_SELECTED_VERSION')
  if len(headers['Name'])!=1 or canonical(headers['Name'][0])!=name or headers['Version']!=[row['version']]:node_problems.append('METADATA_IDENTITY_MISMATCH')
  py=headers['Requires-Python'];pyok=True;pystatus='NO_DECLARED_REQUIRES_PYTHON'
  if len(py)>1:pyok=False;pystatus='MULTIPLE_REQUIRES_PYTHON'
  elif len(py)==1:
   try:pyok=SpecifierSet(py[0]).contains(Version(env['python_full_version']),prereleases=True);pystatus='SATISFIED' if pyok else 'INCOMPATIBLE_REQUIRES_PYTHON'
   except ValueError:pyok=False;pystatus='INVALID_REQUIRES_PYTHON'
  if not pyok:node_problems.append(pystatus)
  for code in node_problems:problems.append({'origin':name,'index':None,'dependency':name,'code':code,'selected_version':row['version'],'specifiers':[]})
  active=inactive=0
  for index,literal in enumerate(headers['Requires-Dist']):
   count+=1
   if count>2048:raise ValueError('requirement row cap')
   edge={'origin':name,'index':index,'literal_requirement':literal,'literal_SHA256':digest(literal),'dependency':None,'specifiers':[],'extras':[],'URL_present':False,'marker_applicable':None,'selected_version':None,'issues':[]}
   try:requirement=Requirement(literal)
   except ValueError:edge['issues']=['INVALID_REQUIREMENT'];output_edges.append(edge);problems.append({'origin':name,'index':index,'dependency':None,'code':'INVALID_REQUIREMENT','selected_version':None,'specifiers':[]});continue
   dep=canonical(requirement.name);specs=sorted([[s.operator,s.version] for s in requirement.specifier]);edge['dependency']=dep;edge['specifiers']=specs;edge['extras']=sorted(map(canonical,requirement.extras));edge['URL_present']=requirement.url is not None
   try:applies=True if requirement.marker is None else requirement.marker.evaluate(environment=env.copy())
   except (ValueError,KeyError):applies=None;edge['issues'].append('MARKER_EVALUATION_NOT_READY')
   edge['marker_applicable']=applies
   if applies is False:inactive+=1
   if applies is True:
    active+=1;pending.add(dep)
    if edge['URL_present']:edge['issues'].append('UNSUPPORTED_ACTIVE_URL')
    if edge['extras']:edge['issues'].append('UNSUPPORTED_ACTIVE_EXTRAS')
    candidate,error=selection(dep)
    if error:edge['issues'].append(error)
    else:
     edge['selected_version']=candidate['version']
     try:accept=requirement.specifier.contains(Version(candidate['version']),prereleases=True)
     except ValueError:edge['issues'].append('INVALID_SELECTED_VERSION')
     else:
      if not accept:edge['issues'].append('INCOMPATIBLE_SELECTED_VERSION')
   edge['issues']=sorted(edge['issues']);output_edges.append(edge)
   for code in edge['issues']:problems.append({'origin':name,'index':index,'dependency':dep,'code':code,'selected_version':edge['selected_version'],'specifiers':specs})
  output_nodes.append({'name':name,'version':row['version'],'parsed_version':normalized,'tier':row['tier'],'kind':row['kind'],'source':row['source'],'source_SHA256':row['source_SHA256'],'header_presence':row['presence'],'requires_python_literal':py,'requires_python_status':pystatus,'requires_python_satisfied':pyok,'requirement_rows':len(headers['Requires-Dist']),'active_requirements':active,'inactive_requirements':inactive,'node_issues':sorted(node_problems)})
 problems.sort(key=lambda v:(v['origin'],-1 if v['index']is None else v['index'],str(v['dependency']),v['code']));output_nodes.sort(key=lambda v:v['name']);output_edges.sort(key=lambda v:(v['origin'],v['index']))
 return {'input_SHA256':digest(data),'target_environment':env,'nodes':output_nodes,'edges':output_edges,'issues':problems,'reachable_names':sorted(done),'requirement_rows':count,'closure_complete':not problems,'metadata_only_no_runtime_proof':True,'no_replacement_E867_header_dump':True}
