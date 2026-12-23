from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/run_E797.py').read_text();head=s[:s.index('def parent_source():')]
head=head.replace('E797','E798').replace('selection as choose,request_url,analyze,stop_gate,CAP','query_url,metadata_url,select,analyze,stop_gate,CAP')
head=head.replace('from tools.E796_contract import tree\nfrom tools.E781_contract import strict_json\n','')
worker=s[s.index('def worker(i):'):s.index('\ndef main():')]
a=worker.index('    verify();');b=worker.index("    write(f'{OUT}/{i:02d}_network_start.json'",a)
worker=worker[:a]+'''    verify();plan=read(f'{OUT}/{i:02d}_plan.json')
    assert type(i) is int and i in range(4) and plan['index']==i
    assert plan['url']==(query_url(i) if i<2 else metadata_url(plan['identifier']))
    if i>=2:assert read(OUT+'/selection.json')['selected_identifiers'][i-2]==plan['identifier']
'''+worker[b:]
verify='''def verify():
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E798_{name}.json')['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
'''
tail='''
def main():
    start=time.monotonic();verify();(R/OUT).mkdir(exist_ok=False);(R/RAW).mkdir(parents=True,exist_ok=False)
    write(OUT+'/start.json',dict(utc=now(),parent_pid=os.getpid(),max_GETs=4,deadline_seconds=600))
    plans=[dict(index=i,kind='catalogue',url=query_url(i)) for i in range(2)]
    slots=[{},{}];completed=[];analyses=[];stop=None;i=0;chosen=None
    while i<len(plans):
        remaining=600-(time.monotonic()-start)
        if remaining<=0:stop='TOTAL_DEADLINE';break
        plan=plans[i];write(f'{OUT}/{i:02d}_plan.json',plan)
        sup=supervise([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--request',str(i)],f'{OUT}/{i:02d}_child_launch.json',min(120,remaining));write(f'{OUT}/{i:02d}_supervisor.json',sup)
        if sup['timeout'] or sup['returncode']!=0:stop='CHILD_FAILED_OR_TIMEOUT';break
        r=read(f'{OUT}/{i:02d}_receipt.json');body=b''
        if r['body_path']:
            assert r['body_path']==f'{RAW}/{i:02d}_entity.bin';body=(R/r['body_path']).read_bytes()
        a=analyze(i,r,body,plan['url'],plan.get('identifier'));write(f'{OUT}/{i:02d}_analysis.json',a)
        completed.append(dict(index=i,P1=a['P1'],P2=a['P2']));analyses.append(dict(index=i,kind=plan['kind'],identifier=plan.get('identifier'),analysis=a))
        if i<2:slots[i]=a
        stop=stop_gate(r,body)
        if stop:break
        if i==1:
            chosen=select(slots);write(OUT+'/selection.json',dict(utc=now(),**chosen))
            if not chosen['catalogue_pair_ready']:stop='CATALOGUE_PAIR_NOT_READY';break
            if not chosen['selected_identifiers']:stop='NO_QUALIFIED_HOLDING_IDS';break
            for j,identifier in enumerate(chosen['selected_identifiers'],2):plans.append(dict(index=j,kind='metadata',identifier=identifier,url=metadata_url(identifier)))
        i+=1
    elapsed=time.monotonic()-start
    lead=any(x['analysis'].get('P3')=='VOLUME2_PDF_METADATA_LEAD_ONLY' for x in analyses)
    write(OUT+'/ledger.json',dict(analyses=analyses,selection=chosen,source_role='Catalogue and holding metadata DEVELOPMENT only',file_downloads=0))
    summary=dict(utc=now(),plans=plans,completed=completed,stop_reason=stop,seconds=elapsed,parent_deadline_exceeded=elapsed>600,all_owned_children_ended=True,qualified_volume2_metadata_lead=lead,fixed_direct_Bandini_lookup_closed=not lead,PDF_or_file_downloads=0,image_views=0,native_or_protected_body=False)
    write(OUT+'/summary.json',summary)
    print(json.dumps({k:summary[k] for k in ['stop_reason','seconds','qualified_volume2_metadata_lead','fixed_direct_Bandini_lookup_closed']}))
if __name__=='__main__':worker(int(sys.argv[2])) if len(sys.argv)>1 and sys.argv[1]=='--request' else main()
'''
with (R/'tools/run_E798.py').open('x',encoding='utf8') as f:f.write(head+verify+'\n'+worker+tail)
with (R/'tools/run_E798_network_authorized.py').open('x',encoding='utf8') as f:f.write((R/'tools/run_E791_network_authorized.py').read_text().replace('E791','E798'))
with (R/'tools/view_E798_next.py').open('x',encoding='utf8') as f:f.write((R/'tools/view_E796_next.py').read_text().replace('E796','E798'))
print('E798 bounded four-request runner constructed without requests')
