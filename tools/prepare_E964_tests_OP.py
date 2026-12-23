from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert not(R/'results/E964/v1/raw').exists()
s=(R/'tools/E957_qualification_helpers.py').read_bytes().decode().replace('E957','E964');a=s.index('POS=');b=s.index('\ndef envelope',a);s=s[:a]+"POS='Singulion Voynich IDENTITY UNIT RULE SOURCE CONTROL MEANING'\nNEG='Singulion Voynich IDENTITY only'\n"+s[b:];a=s.index('def decisions(');b=s.index('\ndef window_inputs',a)
s=s[:a]+'''def decisions(kind='positive'):
 d=dict(assessable=kind!='unassessed',claims=[],observations=['Owned artificial fixture only.'],inferences=[],unknowns=['Owned unavailable or unassessed context.']if kind=='unassessed'else[],public_native_text_example_observed=kind=='quarantine')
 if kind!='unassessed':
  for field,lit in [('PRIMARY_IDENTITY','IDENTITY'),('UNIT_DEFINITION','UNIT'),('COMPLETE_RULE','RULE'),('SOURCE_ROLE','SOURCE'),('INDEPENDENT_CONTROL','CONTROL'),('SEMANTIC_INVERSE','MEANING')]:
   if kind=='negative'and field!='PRIMARY_IDENTITY':continue
   d['claims'].append(dict(field=field,literal=lit,scope='CURRENT_METHOD',interpretation='Owned fixture interpretation, not a source finding.',confidence='HIGH'))
 return d
'''+s[b:];ast.parse(s);(R/'tools/E964_qualification_helpers.py').open('xb').write(s.encode())
s=(R/'tools/qualify_E957_outer.py').read_bytes().decode().replace('E957','E964');ast.parse(s);(R/'tools/qualify_E964_outer.py').open('xb').write(s.encode())
s=(R/'tools/qualify_E957.py').read_bytes().decode().replace('E957','E964').replace('secondary_TRAIN_prediction_pass','secondary_control_prediction_pass');a=s.index('for name,body,expected in');b=s.index('\ne=envelope();',a)
sourcecases='''for name,body,expected in [('positive',POS,[True,True]),('ASCII case',POS.swapcase(),[True,True]),('name prefix','x'+POS,[False,True]),('name suffix',POS.replace('Singulion','Singulionx'),[False,True]),('other prefix',POS.replace('Voynich','xVoynich'),[True,False]),('other suffix',POS.replace('Voynich','Voynichx'),[True,False]),('nonBMP','🙂 '+POS,[True,True]),('cutoff tail','x'*15990+' Singulion'+' tail',[False,False]),('cutoff EOF','x'*15990+' Singulion',[True,False]),('65 names','Singulion '*65,[False,False]),('64 names','Singulion '*64,[True,False]),('empty','',[False,False]),('error','Owned unavailable source',[False,False]),('ASCII underscore','Singulion_Voynich',[False,False]),('Unicode boundary','éSingulion Voynich🙂',[True,True])]:test(name,envelope(body),expected,refuse=name=='65 names')
for delimiter in [' ', '\\n','\\t','"',"'",'[',']','(',')','{','}','<','>',',','`','.','?','/','-']:test('delimiter '+repr(delimiter),envelope('Singulion Voynich'+delimiter),[True,True])
for name,value in [('blocks',{'content':[{'type':'text','text':'Singulion '},{'type':'image','text':'ignored'},{'type':'text','text':'Voynich'}]}),('canonical',{'name':'Singulion','topic':'Voynich'})]:test(name,envelope(value),[True,True])
'''
s=s[:a]+sourcecases+s[b:];a=s.index("claims('positive'");b=s.index('\nfull=[]',a)
claimtests='''claims('positive',decisions(),[True,True]);claims('unassessed',decisions('unassessed'),[None,None]);claims('quarantine',decisions('quarantine'),[None,None]);claims('negative',decisions('negative'),[False,False])
for field,want in [('PRIMARY_IDENTITY',[False,False]),('UNIT_DEFINITION',[False,True]),('COMPLETE_RULE',[False,True]),('SOURCE_ROLE',[True,False]),('INDEPENDENT_CONTROL',[True,False]),('SEMANTIC_INVERSE',[True,True])]:
 d=decisions();d['claims']=[c for c in d['claims']if c['field']!=field];claims('missing '+field,d,want);ll=assemble(d,frames,'0'*64);assert C(ll,frames)['semantic_documentary_gate']is False
for scope in ['OTHER_RESOURCE','GENERAL','UNRESOLVED']:
 d=decisions();[x.update(scope=scope)for x in d['claims']];claims('scope '+scope,d,[False,False])
for confidence in ['MEDIUM','LOW']:
 d=decisions();[x.update(confidence=confidence)for x in d['claims']];claims('confidence '+confidence,d,[False,False])
for name,mut in [('old enum',lambda d:d['claims'][0].update(field='GT_MEANING')),('missing literal',lambda d:d['claims'][0].update(literal='absent')),('bool span',lambda d:d['claims'][0].update(literal_start=True)),('wrong span',lambda d:d['claims'][0].update(literal_start=0)),('bad note',lambda d:d.update(observations=[False])),('surrogate note',lambda d:d.update(observations=['\\ud800'])),('duplicate',lambda d:d['claims'].append(copy.deepcopy(d['claims'][0]))),('unknown schema',lambda d:d.update(extra=True))]:d=decisions();mut(d);claims(name,d,bad=True)
f=copy.deepcopy(frames);[x.update(record_identity_literals_pass=False)for x in f.values()];claims('identity refusal',decisions(),bad=True,fs=f)
f=copy.deepcopy(frames);f['B']['window']='changed';claims('different common body',decisions(),bad=True,fs=f)
f=copy.deepcopy(frames)
for x in f.values():x['window']+=' UNIT';x['window_UTF8_SHA256']=hashlib.sha256(x['window'].encode()).hexdigest()
claims('ambiguous literal',decisions(),bad=True,fs=f);d=decisions();d['claims'][1]['literal_start']=f['A']['window'].index('UNIT');claims('explicit ambiguous literal',d,[True,True],fs=f)
for count in [25,26]:
 text=' '.join('w'+str(i)for i in range(count));fs={r:dict(role=r,window=text,window_UTF8_SHA256=hashlib.sha256(text.encode()).hexdigest(),record_identity_literals_pass=True)for r in ['A','B']};d=decisions('unassessed');ledger=assemble(d,fs,'0'*64);ledger['roles']['A']['assessable']=ledger['roles']['B']['assessable']=True;ledger['roles']['A']['claims']=[dict(field='OTHER',scope='UNRESOLVED',literal=text,start=0,end=len(text),interpretation='Owned.',confidence='LOW')]
 vals=[]
 for checker in [C,D]:
  try:vals.append(checker(ledger,fs))
  except ValueError:vals.append('REFUSED')
 assert vals[0]==vals[1]and(vals[0]=='REFUSED'if count==26 else vals[0]['global_literal_words']==25);claimcases.append(dict(name='global words '+str(count),pass_check=True))
ledger=assemble(decisions(),frames,'0'*64);ledger['roles']['B']['claims']=[];assert C(ledger,frames)==D(ledger,frames)and C(ledger,frames)['P0']=='NOT_READY_TECHNICAL_GATE';claimcases.append(dict(name='readiness disagreement',pass_check=True))
'''
s=s[:a]+claimtests+s[b:];needle="io.write(io.BASE+'/qualification.json'";at=s.index(needle);s=s[:at]+"t=io.owned([io.WORKER,'-I','-S','-B','-c','print(1)'],root+'/standalone',20);io.write(root+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended']\n"+s[at:];ast.parse(s);(R/'tools/qualify_E964.py').open('xb').write(s.encode())
s=(R/'tools/freeze_E957.py').read_bytes().decode().replace('E957','E964');ast.parse(s);(R/'tools/freeze_E964.py').open('xb').write(s.encode())
write('data/metadata/E964_tests_preparation.json',dict(utc=now(),template_bindings={p:sha(p)for p in ['tools/E957_qualification_helpers.py','tools/qualify_E957.py','tools/qualify_E957_outer.py','tools/freeze_E957.py']},new_unit_method_tests_presource=True,independent_semantic_control_and_quarantine_tests=True,no_request=True));print('E964 owned unit/complete-rule/control/semantic tests and two-phase outer qualification prepared.')
