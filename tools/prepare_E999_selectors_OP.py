from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E999_preregistration.json')['bindings'].items():assert sha(p)==h,p
bindings={}
for role,name in [('A','E914_contract.py'),('B','E914_reference.py')]:
 s=(R/'tools'/name).read_text();s=s.replace('def project(','def _literal_project(').replace("CLOSED='https://diuf.unifr.ch/main/hisdoc/diva-hisdb'","CLOSED='UNUSED_NO_OLD_ROUTE_IN_THIS_NEW_NAMESPACE'").replace("'hisdb'","'muscima'").replace('full[:8000]','full').replace('text[:8000]','text').replace('full[8000:]','full[len(full):]').replace('text[8000:]','text[len(text):]')
 if role=='A':
  start=s.index('PATTERN=re.compile');end=s.index('\n',start);s=s[:start]+"PATTERN=re.compile(r'(?<![A-Za-z0-9_:/@?&=.-])https://ufal\\.mff\\.cuni\\.cz/[A-Za-z0-9][A-Za-z0-9._~+/-]{0,239}(?=$|[\\s\"\\x27()\\[\\]{}<>`,])')"+s[end:]
  s=s.replace("eligible=url.rstrip('/')!=CLOSED","eligible=True").replace("window = full\n","if len(full)>16384:raise ValueError('complete representation cap')\n    window = full\n")
 else:
  s=s.replace("if host!='unifr.ch'and not host.endswith('.unifr.ch'):continue","if host!='ufal.mff.cuni.cz':continue").replace("set('._~/-')","set('._~+/-')").replace("eligible=uri.rstrip('/')!='https://diuf.unifr.ch/main/hisdoc/diva-hisdb'","eligible=True").replace(" window=text;"," if len(text)>16384:raise ValueError('complete representation cap')\n window=text;")
 s=s.replace('NEW_LITERAL_LEAD_ONLY','PROPOSED_LITERAL_LOCATOR_ONLY')
 wrapper='''
def project(envelope,call):
 if type(envelope)is not dict or set(envelope)!={'index','call_args','started_utc','finished_utc','return_value','tool_raised'}:raise ValueError('exact envelope')
 value=envelope['return_value'];flag=value.get('isError',False)if type(value)is dict else False
 if type(flag)is not bool:raise ValueError('explicit service flag type')
 size=len(json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8'))
 if size>2**21:raise ValueError('serialized return cap')
 error=envelope['tool_raised']is True or flag
 safe=dict(envelope)
 if error:safe['return_value']=''
 p=_literal_project(safe,call);p.pop('window',None);p['serialized_return_bytes']=size;p['explicit_tool_or_service_error']=error;p['complete_admitted_representation']=not error
 if error:
  p['prediction_pass']=None;p['selected_URL']=None;p['unique_candidate_URLs']=[];p['literal_occurrences']=[]
  for key in ['full_representation_scalars','window_scalars','unread_remainder_scalars','full_representation_UTF8_SHA256','unread_remainder_UTF8_SHA256','window_UTF8_SHA256']:p[key]=None
 return p
'''
 if role=='B':wrapper=wrapper.replace('call):','call):').replace('json.dumps','json.dumps')
 s+='\n'+wrapper;ast.parse(s);target='tools/E999_selector_'+role+'.py';(R/target).open('xb').write(s.encode());bindings[target]=sha(target)
write('data/metadata/E999_selector_preparation.json',dict(utc=now(),source_bindings={'tools/'+name:sha('tools/'+name)for name in ['E914_contract.py','E914_reference.py']},new_bindings=bindings,new_namespace_exact_host=True,whole_representation_cap_not_prefix=True,private_error_payload_not_interpreted_or_displayed=True,no_external_call_or_actual_source_return=True))
print('E999 independent regex/manual locator selectors prepared; whole-return cap, no private-error selection or source prose in projection.')
