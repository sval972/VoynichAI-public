from pathlib import Path
import sys,json,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E849_io as io,E849_contract as p,E849_reference as q,E849_reader as reader
from tools.E849_verify import check
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True,exist_ok=False);cases=[]
def same(label,v,encoded=False):
 b=v if encoded else json.dumps(v,ensure_ascii=False).encode();a=p.inspect(b);z=q.inspect(b);assert a==z,(label,a,z);cases.append(label);return a
urls=['https://example.invalid/image.jpg','https://example.invalid/image.JPEG?x=1','http://example.invalid/a.png#b','https://example.invalid/a/figure/F1/','https://example.invalid/a/figures/F2/','https://example.invalid/mcr182','https://pubmed.ncbi.nlm.nih.gov/21798859/','https://academic.oup.com/283714','https://pmc.ncbi.nlm.nih.gov/articles/PMC123/','https://www.ncbi.nlm.nih.gov/pmc/articles/PMC456/']
for url in urls:
 a=same('class-'+str(len(cases)),url);assert a['qualifying_occurrences']==1 and a['rows'][0]['literal']==url and a['rows'][0]['start']==0 and a['rows'][0]['end']==len(url)
for delim in [' ','\n','\t','\r','<','>','{','}','"',"'",'`','\\','(',')','[',']','\u2003']:
 a=same('delimiter-'+str(len(cases)),urls[0]+delim+'TAIL');assert a['rows'][0]['literal']==urls[0]
for text in ['HTTPS://example.invalid/a.jpg','https://example.invalid/a.jpg,','https://example.invalid/unrelated','https://[bad/figure/x','http://','https://']:
 assert same('not-qualified-'+str(len(cases)),text)['qualifying_occurrences']==0
a=same('pointer-and-Unicode',{'a~/b':[{'x':'🙂 العربية '+urls[0]+' end'}]});row=a['rows'][0];assert row['JSONpointer']=='/a~0~1b/0/x' and row['start']==len('🙂 العربية ') and row['context_before']=='🙂 العربية ' and row['context_after']==' end'
a=same('duplicate-dependent',[urls[0],urls[1],urls[0]]);assert a['rows'][2]['same_literal_prior_occurrence']==0 and a['unique_qualifying_literals']==2
a=same('context-clamps','x'*60+urls[0]+'y'*0+' '+'z'*60);assert len(a['rows'][0]['context_before'])==40 and len(a['rows'][0]['context_after'])==40
a=same('related-PMC-is-not-this-article',urls[-1]);assert a['rows'][0]['classes']==['PMC_PAGE'] and not a['image_or_figure_locator_present']
a=same('Unicode-casefold-classification','https://example.invalid/figureſ/F1/');assert a['rows'][0]['classes']==['FIGURE_PAGE']
assert same('candidate64',urls[0]+'\n' if False else [urls[0]]*64)['ready']
assert same('candidate65',[urls[0]]*65)['reason']=='CANDIDATE_COUNT_CAP'
assert same('URL-cap','https://example.invalid/figure/'+'x'*2050)['reason']=='CANDIDATE_URL_CAP'
assert same('input-cap',b'x'*4194305,True)['reason']=='INPUT_CAP'
v='SYNTHETIC'
for _ in range(65):v=[v]
assert same('depth-cap',v)['reason']=='TRAVERSAL_CAP'
for b in [b'{',b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":1e999}',b'\xff',b'{"x":"\\ud800"}']:assert not same('badJSON-'+str(len(cases)),b,True)['ready']
assert reader.text(same('bounded-display',[urls[0]])).isascii()
try:reader.text({'SYNTHETIC':'x'*17000})
except ValueError:cases.append('display-cap-refused')
else:raise AssertionError('display')
src=OUT+'/synthetic_source.json';io.write(src,{'source':'SYNTHETIC '+urls[0]});out=OUT+'/worker_run';io.local(out).mkdir();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=120));begin=time.monotonic()
for mode in ['producer','reference']:
 x=io.owned([io.WORKER,'-X','utf8','tools/E849_worker.py',mode,src,out+'/'+mode+'.json'],out+'/'+mode,30);io.write(out+'/'+mode+'_supervisor.json',x);assert x['returncode']==0 and x['child_ended'] and not x['timeout']
io.write(out+'/summary.json',dict(utc=io.now(),seconds=time.monotonic()-begin,complete=True,all_owned_children_ended=True,children=2,network_requests=0));assert check(out,src)['P0']=='PASS_SCOPED_PROVENANCE';cases.append('actual-worker-verifier-positive')
path=out+'/reference.json';v=io.read(path);io.local(path).rename(io.local(out+'/preserved_reference.json'));v['value']['rows'][0]['start']+=1;io.write(path,v)
try:check(out,src)
except AssertionError:cases.append('actual-corrupted-offset-rejected')
else:raise AssertionError('corruption')
for mode in ['missing','failed','deadline']:
 base=OUT+'/stage_'+mode;io.local(base).mkdir();io.write(base+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=120));children=0
 if mode=='failed':
  cmd=[io.WORKER,'-X','utf8','tools/E849_worker.py','producer',src,base+'/producer.json'];x=io.owned([io.WORKER,'-X','utf8','-c','raise SystemExit(7)'],base+'/producer',5);l=io.read(base+'/producer_launch.json');io.local(base+'/producer_launch.json').rename(io.local(base+'/original_launch.json'));l.update(command=cmd,SYNTHETIC=True);io.write(base+'/producer_launch.json',l);x.update(command=cmd,SYNTHETIC=True);io.write(base+'/producer_supervisor.json',x);children=1
 io.write(base+'/summary.json',dict(utc=io.now(),seconds=121 if mode=='deadline' else 0,complete=False,all_owned_children_ended=True,children=children,network_requests=0,SYNTHETIC=True));assert check(base,src)['P0']=='PARTIAL_REQUIRED_STAGE_OR_DEADLINE';cases.append('partial-'+mode)
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',0.1)]:
 x=io.owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout);io.write(OUT+'/process_'+label+'_terminal.json',x);assert x['child_ended'] and x['timeout']==(label=='timeout') and (x['returncode']==0)==(label=='success');controls.append(dict(mode=label,returncode=x['returncode'],timeout=x['timeout'],child_ended=True))
readers=[]
for label in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 base=OUT+'/reading_'+label;io.local(base).mkdir();io.write(base+'/intent.json',dict(utc=io.now(),SYNTHETIC=True));path=base+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"status":"COMPLETE","note":"\\ud800"}')
 else:
  with io.local(path).open('x',encoding='utf8') as f:json.dump(dict(status=label,note='Synthetic العربية 🙂 byte path.'),f,ensure_ascii=False)
 x=io.owned([io.WORKER,'-X','utf8','tools/record_E849_reading.py',base,path],base+'/child',10);io.write(base+'/terminal.json',x);assert x['child_ended'] and (x['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(dict(mode=label,returncode=x['returncode'],child_ended=True))
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_worker_and_corruption_cases=2,partial_branches=3,real_owned_process_controls=controls,actual_reader_cases=readers,real_network_requests=0));print(json.dumps(dict(status='PASS',checks=len(cases))))
