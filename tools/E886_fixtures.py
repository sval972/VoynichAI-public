import copy
from tools import E886_io as io
def documents(reg,location='https://SYNTHETIC.invalid/SYNTHETIC_PATH?SYNTHETIC_SIGNED_KEY=DO_NOT_VIEW',reason='URL_COMPONENTS'):
 return dict(URL=reg['limits']['URL'],status=302,headers=[['Content-Length','0'],['Location',location]]),dict(type='ValueError',message=reason)
def make(folder,variant='good'):
 io.local(folder).mkdir();reg=copy.deepcopy(io.read(io.REG));h,e=documents(reg)
 if variant=='wrong_reason':e['message']='EXACT_HOST_FORM'
 elif variant=='unknown_message':e['message']='SYNTHETIC_UNREVIEWED_MESSAGE'
 elif variant=='duplicate_location':h['headers'].append(['LOCATION','https://SYNTHETIC.invalid/second'])
 elif variant=='wrong_status':h['status']=200
 elif variant=='wrong_source_URL':h['URL']='https://huggingface.co/SYNTHETIC_OTHER'
 elif variant=='admitted_location':h['headers'][1][1]='https://huggingface.co/SYNTHETIC_NEXT'
 sources=[]
 for label,value in [('headers',h),('refusal',e)]:
  p=folder+'/'+label+'.json';io.write(p,value);sources.append(dict(label=label,path=p,**io.identity(io.local(p))))
 reg['sources']=sources;return dict(reg=reg,SYNTHETIC_NO_NETWORK_NO_ACTUAL_METADATA_PARSE=True)
