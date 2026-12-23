from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/run_E791.py').read_text()
start=s.index('def worker(i):');end=s.index('\ndef main():',start)
head=s[:start].replace('E791','E792').replace('selection as choose,request_url,analyze,stop_gate,CAP,TERMS','selection as choose,request_url,analyze,stop_gate,CAP')
a=head.index('def parent_source():');b=head.index('\ndef verify():',a)
head=head[:a]+"def parent_source():return (read('data/raw/external_methods/E791/00_entity.bin'),read('data/raw/external_methods/E789/00_entity.bin'))\n"+head[b:]
worker=s[start:end].replace('def worker(i):','def worker():\n    i=0').replace("selection['field_row_index']==12","selection['query_record_index']==0 and selection['pointer']==607275").replace("request_url(i,selection['token'])","request_url(selection['token'],selection['pointer'])").replace("i in (0,1)","i==0")
worker=worker.replace("plan=read(f'{OUT}/{i:02d}_plan.json')","plan=read(f'{OUT}/{i:02d}_plan.json')")
tail='''
def main():
    start=time.monotonic();verify();(R/OUT).mkdir(exist_ok=False);(R/RAW).mkdir(parents=True,exist_ok=False)
    selection=choose(*parent_source());write(OUT+'/source_selection.json',dict(utc=now(),**selection))
    write(OUT+'/start.json',dict(utc=now(),parent_pid=os.getpid(),max_GETs=1,deadline_seconds=180))
    stop=None;analysis=None;ended=True
    if not selection['ready']:stop='SOURCE_GATE_NOT_READY'
    else:
        plan=dict(index=0,kind='descriptive_metadata',url=request_url(selection['token'],selection['pointer']))
        write(OUT+'/00_plan.json',plan)
        sup=supervise([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--request'],OUT+'/00_child_launch.json',min(120,180-(time.monotonic()-start)))
        write(OUT+'/00_supervisor.json',sup);ended=sup['child_ended']
        if sup['timeout'] or sup['returncode']!=0:stop='CHILD_FAILED_OR_TIMEOUT'
        else:
            r=read(OUT+'/00_receipt.json');body=b''
            if r['body_path']:
                assert r['body_path']==RAW+'/00_entity.bin';body=(R/r['body_path']).read_bytes()
            analysis=analyze(r,body,plan['url'],selection['pointer']);write(OUT+'/00_analysis.json',analysis)
            stop=stop_gate(r,body) or 'ONE_METADATA_REQUEST_COMPLETED_NO_FOLLOWUP'
    elapsed=time.monotonic()-start
    write(OUT+'/summary.json',dict(utc=now(),stop_reason=stop,analysis=analysis,all_owned_children_ended=ended,seconds=elapsed,parent_deadline_exceeded=elapsed>180,max_GETs=1,followup_requests=0,manuscript_body_OCR_vocabulary_or_image_requests=0,native_or_protected_body=False))
    print(json.dumps(dict(stop=stop,seconds=elapsed,all_owned_children_ended=ended,P1=analysis['P1'] if analysis else None)))
if __name__=='__main__':worker() if sys.argv[1:]==['--request'] else main()
'''
with (R/'tools/run_E792.py').open('x',encoding='utf8') as f:f.write(head+worker+tail)
wrapper=(R/'tools/run_E791_network_authorized.py').read_text().replace('E791','E792')
with (R/'tools/run_E792_network_authorized.py').open('x',encoding='utf8') as f:f.write(wrapper)
print('E792 source-free runner construction complete')
