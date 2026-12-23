"""Cache pinned primary-repository metadata; never download manuscript corpora."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parents[1]
output=ROOT/'data/raw/comparisons/lindemann_bowern'
output.mkdir(parents=True,exist_ok=True)
manifest_path=ROOT/'data/metadata/comparison_source_manifest.json'

def get(url):
    with urlopen(Request(url,headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=45) as r:
        data=r.read(5_000_001)
        assert len(data)<=5_000_000
        return data

if manifest_path.exists():
    manifest=json.loads(manifest_path.read_text('utf-8'))
    for item in manifest['files']:
        target=ROOT/item['path']
        url=item['url']
        if target.name=='commit.json':
            url='https://api.github.com/repos/chirila/Voynich-public/commits/'+manifest['commit_sha']
        data=target.read_bytes() if target.exists() else get(url)
        assert hashlib.sha256(data).hexdigest()==item['sha256'],'Pinned metadata-byte mismatch; inspect before replacing.'
        if not target.exists():target.write_bytes(data)
else:
    commit_url='https://api.github.com/repos/chirila/Voynich-public/commits/master'
    commit_data=get(commit_url)
    commit=json.loads(commit_data)
    tree_url='https://api.github.com/repos/chirila/Voynich-public/git/trees/'+commit['commit']['tree']['sha']+'?recursive=1'
    tree_data=get(tree_url)
    tree=json.loads(tree_data)
    assert not tree.get('truncated')
    (output/'commit.json').write_bytes(commit_data)
    (output/'repository_tree.json').write_bytes(tree_data)
    manifest={'source_id':'LB2020','repository':'https://github.com/chirila/Voynich-public','commit_sha':commit['sha'],
        'tree_sha':tree['sha'],'retrieved_at':datetime.now(timezone.utc).isoformat(),'scope':'Metadata inventory only; no manuscript text loaded',
        'files':[{'path':(output/name).relative_to(ROOT).as_posix(),'url':url,'sha256':hashlib.sha256(data).hexdigest()} for name,url,data in [('commit.json',commit_url,commit_data),('repository_tree.json',tree_url,tree_data)]],
        'rights':'Repository-specific/source-specific reuse terms not yet established; local research cache only.'}
    manifest_path.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
tree=json.loads((output/'repository_tree.json').read_text('utf-8'))
assert not tree.get('truncated') and tree['sha']==manifest['tree_sha']
print(json.dumps({'commit':manifest['commit_sha'],'tree':tree['sha'],'entries':len(tree['tree']),'scope':'Metadata only; pinned on subsequent runs.'}))
