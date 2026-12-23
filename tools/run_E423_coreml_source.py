from pathlib import Path
import sys,time,tarfile,urllib.request
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E419_exact_assets import validate_asset,check_bytes
from tools.E421_static_zip import safe_member,import_inventory
P=load('data/metadata/E423_preregistration.json');verify_bindings(P['bindings']);a=validate_asset(P['asset']);R=Path('results/E423/v1');R.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=Path(a['path']);assert not q.exists();q.parent.mkdir(parents=True,exist_ok=True);partial=q.with_name(q.name+'.partial');assert not partial.exists()
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kw):return None
with urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(a['url'],headers={'User-Agent':'VoynichAI source portability research','Accept-Encoding':'identity'}),timeout=P['timeout']) as response:
    rec=dict(url=a['url'],http_status=response.status,headers=dict(response.headers.items()),requests=1);assert response.status==200
    dump(R/'download_receipt.json',rec);data=response.read(a['size']+1);partial.write_bytes(data);h=check_bytes(data,a);rec.update(h);partial.rename(q);rec['path']=q.as_posix();dump(R/'download_receipt.json',rec)
directory=[];selected={};total=0
with tarfile.open(q,'r:gz') as archive:
    for member in archive:
        if time.monotonic()-start>P['maximum_seconds']:raise TimeoutError('Cooperative deadline')
        safe_member(member.name)
        if member.issym() or member.islnk() or not (member.isfile() or member.isdir()):raise ValueError('Unexpected tar member type')
        total+=member.size
        if total>64*1024*1024 or len(directory)>=5000:raise ValueError('Tar directory cap')
        directory.append(dict(name=member.name,size=member.size,type='file' if member.isfile() else 'directory'))
        if member.name in P['members']:
            if not member.isfile() or member.size>2*1024*1024:raise ValueError('Selected member cap/type')
            body=archive.extractfile(member).read();dest=R/'source'/member.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(body)
            selected[member.name]=dict(member=member.name,status='PRESERVED_STATIC',path=dest.as_posix(),bytes=len(body),sha256=sha(dest),imports=import_inventory(body.decode('utf8')) if member.name.endswith('.py') else None)
rows=[selected.get(n,dict(member=n,status='MISSING')) for n in P['members']];assert sum(r.get('bytes',0) for r in rows)<=10*1024*1024
dump(R/'tar_directory.json',directory);dump(R/'selected_members.json',rows);dump(R/'producer_summary.json',dict(status='pass',body_seconds=time.monotonic()-start,source_archive_bytes=len(data),tar_entries=len(directory),tar_declared_bytes=total,selected_bytes=sum(r.get('bytes',0) for r in rows),no_execution_install_inference=True,no_new_corpus_or_graphics=True));print(dict(status='pass',tar_entries=len(directory),members=[(r['member'],r['status']) for r in rows]))
