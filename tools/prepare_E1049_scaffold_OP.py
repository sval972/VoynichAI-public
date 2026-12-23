from pathlib import Path
R=Path(__file__).resolve().parents[1]
def save(name,s):(R/'tools'/name).open('x',encoding='utf8',newline='\n').write(s)
for component in ['worker','driver','lifecycle']:
 s=(R/('tools/E1048_'+component+'.py')).read_text(encoding='utf8').replace('E1048','E1049').replace('CENSORED_LOGICAL_PAIRS','CENSORED_LOGICAL_TERMS').replace('RECORDED_GROUP_COUNT_REPEATABILITY_ONLY','EXACT_CROSSED_GROUP_VARIATION_ONLY')
 if component=='worker':
  s=s.replace('from tools.E1049_summary import summarize\n','').replace("else:matched,controls=result;tables=dict(source=source,matched=matched,controls=controls);value=summarize(source,matched,controls,p)","else:value,contributions=result;tables=dict(source=source,contributions=contributions)")
  s=s.replace("if fault=='disagreement'and value is not None:","if not owned and value is not None:assert value['sums_of_squares']['repetition']==[92,1]\n if fault=='disagreement'and value is not None:")
 elif component=='driver':
  s=s.replace("['ledgers']['matched']","['ledgers']['contributions']").replace("grouping diagnostic ended","crossed variation diagnostic ended")
  s=s.replace("if not owned:io.inputs()\n paths=", "if not owned:\n  io.inputs()\n  if value is not None:assert value['sums_of_squares']['repetition']==[92,1]\n paths=")
 else:
  s=s.replace('import sys,os,json,subprocess','import sys,os,json,subprocess,hashlib,fractions,decimal,bisect')
  s=s.replace(' return base()',' paths={r[\'path\']for r in base()}|{m.__file__.replace(\'\\\\\',\'/\')for m in [fractions,decimal,bisect]};return [dict(path=p,sha256=hashlib.sha256(open(p,\'rb\').read()).hexdigest())for p in sorted(paths)]')
  s=s.replace('E1049 supplied TRAIN grouping count: conditional repeatability only.','E1049 adaptive saved TRAIN exact crossed variation only.').replace('Matrices: ordered counts1..5; differences-4..4. Writer rows: id,matched equal,total,control equal,total.','All sums and shares are exact rational pairs [numerator,denominator].').replace('Not physical contact, prediction accuracy or native decipherment.','Descriptive adaptive arithmetic, not causal variance, physical truth or decipherment.')
  s=s.replace("'tools/E1047_io.py'","'tools/E1048_io.py','tools/E1047_io.py'")
  s=s.replace('actual_source_pairing_runs','actual_source_decomposition_runs').replace('before source pairing','before source decomposition').replace('TRAIN grouping diagnostic','TRAIN crossed-variation diagnostic')
 save('E1049_'+component+'.py',s)
for old,new in [('freeze_E1048.py','freeze_E1049.py'),('issue_E1048_launch.py','issue_E1049_launch.py'),('prepare_E1048_reading.py','prepare_E1049_reading.py'),('record_E1048_reading.py','record_E1049_reading.py'),('close_E1048.py','close_E1049.py')]:save(new,(R/'tools'/old).read_text(encoding='utf8').replace('E1048','E1049'))
