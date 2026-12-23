from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
import sys,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('data/raw/LR005_source_availability');responses=load('data/metadata/LR005_HTTP_response_manifest.json')['responses']+load('data/metadata/LR005_historical_snapshot_response_manifest.json')['responses'];assert len(responses)==21
for z in responses:assert sha(z['path'])==z['sha256'] and Path(z['path']).stat().st_size==z['bytes']
commits=load(O/'HK_commits.json');assert len(commits)==7 and commits[0]['sha']=='e86ef47f79fef9a68438260436050a37e29d4c45';paths=set();trees=[]
for i,c in enumerate(commits):
 tree=load(O/f'HK_tree_{i:02d}_{c["sha"]}.json')
 if 'tree' in tree:
  assert tree['truncated'] is False;blobpaths=[z['path'] for z in tree['tree'] if z['type']=='blob'];paths.update(blobpaths);trees.append(dict(commit=c['sha'],tree=c['commit']['tree']['sha'],blob_files=len(blobpaths),status='HTTP200tree'))
 else:
  assert i==3 and c['commit']['tree']['sha']==hashlib.sha1(b'tree 0\0').hexdigest();trees.append(dict(commit=c['sha'],tree=c['commit']['tree']['sha'],blob_files=0,status='HTTP404preserved_canonicalemptytreeSHAidentified'))
assert len(paths)==17 and not any(p.lower().endswith(('.tra','.tes','.dev','.lm')) or '/' in p for p in paths);readme=(O/'HK_README.txt').read_text();assert 'not able to' in readme and 'licensing and space' in readme;upstream=[]
for prefix,slug in [('EM','eric-muller/udhr'),('BU','behnam/unicode-udhr')]:
 repo=load(O/(prefix+'_repository.json'));head=load(O/(prefix+'_head_commit.json'));tree=load(O/(prefix+'_tree.json'));assert tree['truncated'] is False;translationpaths=sorted(z['path'] for z in tree['tree'] if z['type']=='blob' and z['path'].startswith('data/udhr/udhr_') and z['path'].endswith('.xml'));before=load(O/(prefix+'_pre2016_commit.json'));assert before==[];upstream.append(dict(repository=slug,head=head['sha'],head_committer_utc=head['commit']['committer']['date'],repository_created_utc=repo['created_at'],translation_XML_file_paths=len(translationpaths),before_release_commit_query_records=len(before),translation_paths=translationpaths,original380_cohort_identified=False,text_files_acquired=False))
class Text(HTMLParser):
 def __init__(self):super().__init__();self.fragments=[]
 def handle_data(self,x):self.fragments.append(x)
h=Text();h.feed((O/'Unicode_UDHR_notice.html').read_text());text=' '.join(' '.join(h.fragments).split());assert 'January 2024' in text and 'no longer hosting' in text;P=Path('data/processed/LR005_source_availability');assert not P.exists();P.mkdir(parents=True);(P/'Unicode_notice_text.txt').write_text(text,encoding='utf-8');dump(P/'source_inventory.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),responses=len(responses),successful_responses=sum(z['status']==200 for z in responses),preserved_HTTP404_responses=sum(z['status']==404 for z in responses),author_head=commits[0]['sha'],author_visible_commits=len(commits),author_state_trees=trees,author_union_blob_paths=sorted(paths),author_experiment_input_files_found=0,upstream=upstream,Unicode_host_retirement='January2024',exact_original380_cohort_unresolved=True,no_translation_or_native_text_acquisition=True,verifier_sha256=sha(__file__),raw_HTTP_hashes_verified=len(responses)));print(dict(responses=len(responses),author_files=len(paths),upstream_file_paths=[z['translation_XML_file_paths'] for z in upstream]))
