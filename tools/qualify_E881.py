from pathlib import Path
import sys,json,copy,time,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E881_io as io,E881_producer as p,E881_reference as q
from tools.run_E881 import pipeline
from tools.E881_verify import check
from tools.E881_reader import text
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True);cases=[]
CODE="""def _syscmd_ver():
    commands = ('ver', 'command /c ver', 'cmd /c ver')
    return subprocess.check_output(commands[0], shell=True)  # INLINE
# comment after function not part of selected span
def _win32_ver():
    return _syscmd_ver()
def win32_ver():
    return _win32_ver()
"""
def spec(anchors=None):return dict(source_cap=262144,token_cap=100000,AST_node_cap=50000,selected_functions=['_syscmd_ver','_win32_ver','win32_ver'],observed_line_anchors=anchors or {'_syscmd_ver':3,'_win32_ver':6,'win32_ver':8},expected_command_literals=['ver','command /c ver','cmd /c ver'])
def pair(raw,data=None):
 data=spec() if data is None else data;a=p.analyze(raw,data);b=q.analyze(raw,data);assert a==b,(a,b);return a
v=pair(CODE.encode());assert v['prediction_all_static_occurrences'] and [(r['start_line'],r['end_line']) for r in v['units']]==[(1,3),(5,6),(7,8)] and v['units'][0]['source_excerpt']==''.join(CODE.splitlines(keepends=True)[:3]);cases.append('hand_exact_three_function_lines_inline_comment_hash_and_predicates')
for label,body,anchors in [('CRLF',CODE.replace('\n','\r\n'),None),('Unicode_prefix','# pi = π\n'+CODE,{'_syscmd_ver':4,'_win32_ver':7,'win32_ver':9}),('fake_def_string','BANNER="def _syscmd_ver(): fake"\n'+CODE,{'_syscmd_ver':4,'_win32_ver':7,'win32_ver':9}),('conditional_indent','if True:\n'+''.join('    '+line for line in CODE.splitlines(keepends=True)),{'_syscmd_ver':4,'_win32_ver':7,'win32_ver':9}),('formfeed_whitespace','\f'+CODE,None),('multiline_header',CODE.replace('def _syscmd_ver():','def _syscmd_ver(\n    x=None,\n):'),{'_syscmd_ver':5,'_win32_ver':8,'win32_ver':10}),('duplicate_after_anchor',CODE+'def _syscmd_ver(): return 0\n',None),('duplicate_singleline_before_anchor','def _syscmd_ver(): return 0\n'+CODE,{'_syscmd_ver':4,'_win32_ver':7,'win32_ver':9})]:
 assert pair(body.encode('utf8'),spec(anchors))['prediction_all_static_occurrences'];cases.append(label+'_exact_independent_agreement')
for label,body,field,want in [
 ('wrong_literal',CODE.replace("'command /c ver'","'WRONG'"),'exact_three_command_literal',False),
 ('call_arguments_not_tuple',CODE.replace("commands = (","commands = f("),'exact_three_command_literal',False),
 ('raw_string_unsupported_predicate',CODE.replace("'ver'","r'ver'",1),'exact_three_command_literal',False),
 ('shell_false',CODE.replace('shell=True','shell=False'),'check_output_shell_literal_true',False),
 ('shell_wrapped_true',CODE.replace('shell=True','shell=((True))'),'check_output_shell_literal_true',True),
 ('shell_conditional_not_literal',CODE.replace('shell=True','shell=True if False else False'),'check_output_shell_literal_true',False),
 ('nested_keyword_not_outer',CODE.replace('commands[0], shell=True','f(shell=True)'),'check_output_shell_literal_true',False),
 ('attribute_owner_different',CODE.replace('subprocess.check_output','other.subprocess.check_output'),'check_output_shell_literal_true',False),
 ('private_attribute_not_direct',CODE.replace('return _syscmd_ver()','return receiver._syscmd_ver()'),'private_version_direct_syscmd_call',False),
 ('public_not_called',CODE.replace('return _win32_ver()','return _win32_ver'),'public_version_direct_private_call',False)]:
 assert pair(body.encode())['predicates'][field]==want;cases.append(label)
ambiguous="""def _syscmd_ver():
    def _syscmd_ver():
        commands=('ver','command /c ver','cmd /c ver')
        return subprocess.check_output(commands[0],shell=True)
    return 0
def _win32_ver():
    return _syscmd_ver()
def win32_ver():
    return _win32_ver()
"""
for label,raw,data in [('missing',CODE.replace('def win32_ver():','def MISSING():').encode(),spec()),('wrong_anchor',CODE.encode(),spec({'_syscmd_ver':999,'_win32_ver':6,'win32_ver':8})),('async',CODE.replace('def _syscmd_ver():','async def _syscmd_ver():').encode(),spec()),('singleline',b'def _syscmd_ver(): return 0\ndef _win32_ver():\n return _syscmd_ver()\ndef win32_ver():\n return _win32_ver()\n',spec({'_syscmd_ver':1,'_win32_ver':3,'win32_ver':5})),('ambiguous_nested',ambiguous.encode(),spec({'_syscmd_ver':4,'_win32_ver':7,'win32_ver':9})),('lambda_argument_unsupported',CODE.replace('commands[0], shell=True','lambda x=lambda y=0:1,shell=True:0').encode(),spec()),('source_cap',CODE.encode(),{**spec(),'source_cap':10}),('standalone_CR',CODE.replace('\n','\r').encode(),spec()),('invalid_UTF8',CODE.encode()+b'\xff',spec())]:
 for module in [p,q]:
  try:module.analyze(raw,data)
  except (ValueError,SyntaxError,UnicodeError,AssertionError):pass
  else:raise AssertionError((label,module.__name__))
 cases.append(label+'_refused')
for module,limit in [(p,'AST_node_cap'),(q,'token_cap')]:
 try:module.analyze(CODE.encode(),{**spec(),limit:1})
 except ValueError:cases.append(limit+'_own_parser_refuses')
 else:raise AssertionError(limit)
def make(folder,wrong=False):
 io.local(folder).mkdir();raw=folder+'/SYNTHETIC_source.py.bin';io.local(raw).open('xb').write(CODE.encode());data={**spec(), 'source':raw,'source_SHA256':io.sha(raw)};source=folder+'/input.json';io.write(source,dict(data=data,wrong_producer=wrong));return source
for wrong in [False,True]:
 folder=OUT+('/paired_wrong' if wrong else '/paired_good');source=make(folder,wrong);assert pipeline(folder+'/run',source);a=check(folder+'/run',source);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['independent_analyses_agree']==(not wrong);cases.append('actual_owned_synthetic_pair_'+str(wrong))
 if not wrong:good=a
s=text(good);assert s.isascii() and len(s)<18000;cases.append('fixed_source_view_bound')
v=copy.deepcopy(good);v['projection']['units'][0]['source_excerpt']='X'*18001
try:text(v)
except ValueError:cases.append('source_view_cap_refuses')
else:raise AssertionError('viewcap')
stages=[]
for variant in ['failed_worker','missing_result','timeout','deadline','corrupt_receipt']:
 folder=OUT+'/stage_'+variant;source=make(folder)
 def owner(cmd,stem,timeout):
  producer='producer'in cmd
  if producer and variant=='failed_worker':io.write(stem+'.json',dict(SYNTHETIC_COLLISION=True))
  result=io.owned(cmd,stem,.000001 if producer and variant=='timeout' else timeout)
  if producer and variant=='missing_result' and result['returncode']==0:io.local(stem+'.json').rename(io.local(folder+'/preserved_original_result.json'))
  return result
 ticks=iter([0,181,182]) if variant=='deadline' else None;complete=pipeline(folder+'/run',source,owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if variant=='corrupt_receipt':
  path=folder+'/run/reference.json';v=io.read(path);io.local(path).rename(io.local(folder+'/preserved_original_reference.json'));v['source_SHA256']='0'*64;io.write(path,v)
  try:check(folder+'/run',source)
  except AssertionError:stages.append(dict(variant=variant,rejected=True))
  else:raise AssertionError(variant)
 else:assert not complete and check(folder+'/run',source)['P0']=='PARTIAL_REQUIRED_STAGE_OR_DEADLINE';stages.append(dict(variant=variant,P0='PARTIAL_REQUIRED_STAGE_OR_DEADLINE'))
assert not io.local(io.BASE+'/run').exists() and not (R/'cache/E881').exists() and not any(m in sys.modules for m in ['torch','torchvision','open_clip','timm','numpy','PIL','ftfy','safetensors','pydantic','pydantic_core'])
reused=['results/E865/v1/qualification.json','results/E865/v1/qualification_batch.json'];assert all(io.read(p)['status']=='PASS' for p in reused)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,staged_failures=stages,reused_E865_reader5_process3_gate10_NOTfresh=True,reused_bindings={p:io.sha(p) for p in reused},no_actual_platform_source_parsed_or_human_viewed=True,no_source_execution_or_target_imports=True,lambda_argument_context_fails_closed_not_complete_Python_binding_analysis=True,all_owned_children_ended=True));print(json.dumps(dict(status='PASS',cases=len(cases),staged_failures=len(stages))))
