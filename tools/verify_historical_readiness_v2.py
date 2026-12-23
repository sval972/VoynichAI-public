"""Offline E083 audit; independent stdlib ZIP reader and DOM inventory checks."""
import csv, hashlib, io, re, subprocess, sys, zipfile
from pathlib import Path
from datetime import datetime, timezone
from xml.dom import minidom
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load, dump, sha, prior_checks
OUT=ROOT/'results/E083/v1'; RAW=ROOT/'data/raw/E083_sources'
class SparseArchive(io.RawIOBase):
    """Read cached disjoint ranges at original offsets; fail on missing bytes."""
    def __init__(self,size,chunks):self.size=size;self.chunks=sorted(chunks);self.pos=0
    def seekable(self):return True
    def readable(self):return True
    def tell(self):return self.pos
    def seek(self,offset,whence=0):
        self.pos=offset+(0 if whence==0 else self.pos if whence==1 else self.size)
        if self.pos<0:raise ValueError('negative offset')
        return self.pos
    def read(self,n=-1):
        end=self.size if n<0 else min(self.size,self.pos+n);out=[]
        while self.pos<end:
            match=next(((a,b) for a,b in self.chunks if a<=self.pos<a+len(b)),None)
            if match is None:raise ValueError('uncached archive byte '+str(self.pos))
            a,b=match;k=min(end-self.pos,len(b)-(self.pos-a));out.append(b[self.pos-a:self.pos-a+k]);self.pos+=k
        return b''.join(out)
def git_object(kind,data):return hashlib.sha1(kind.encode()+b' '+str(len(data)).encode()+b'\0'+data).hexdigest()
def verify_tree(path,root_hash=None):
    tree=load(path);assert not tree.get('truncated');rows=tree['tree'];by={r['path']:r for r in rows}
    for parent in ['']+[r['path'] for r in rows if r['type']=='tree']:
        children=[r for r in rows if r['path'].rpartition('/')[0]==parent]
        children.sort(key=lambda r:(r['path'].rsplit('/',1)[-1]+('/' if r['type']=='tree' else '')).encode())
        payload=b''.join((r['mode'].lstrip('0')+' '+r['path'].rsplit('/',1)[-1]).encode()+b'\0'+bytes.fromhex(r['sha']) for r in children)
        assert git_object('tree',payload)==((root_hash or tree['sha']) if parent=='' else by[parent]['sha']),parent
    return by
def main():
    assert not (OUT/'validation.json').exists()
    reg=load('data/metadata/E083_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256']
    for p,h in reg['inputs'].items():assert sha(p)==h,p
    prior=prior_checks();acq=load('data/metadata/E083_acquisition.json');attempts=acq['attempts'];limits=reg['limits'];chunks=[];total=load(OUT/'biblia_inventory.json')['total_bytes']
    assert len(attempts)<=limits['http_attempts'];assert sum(r.get('body',{}).get('bytes',0) for r in attempts)==acq['body_bytes']<=limits['total_bytes']
    for r in attempts:
        assert r['started_utc']>reg['frozen_utc']
        assert sha(r.get('fetcher','tools/fetch_historical_readiness_v2.py'))==r['fetcher_sha256']
        for label in ['body','headers']:
            if label in r:
                a=r[label];assert sha(a['path'])==a['sha256'] and (ROOT/a['path']).stat().st_size==a['bytes']
        assert r['body']['bytes']<=r['byte_cap']<=(limits['image_bytes'] if r['kind']=='image' else limits['nonimage_bytes'])
        if 'range' in r:
            headers=(ROOT/r['headers']['path']).read_text(encoding='utf-8');a,b,t=map(int,re.findall(r'(?im)^content-range:\s*bytes (\d+)-(\d+)/(\d+)',headers)[-1]);assert t==total and b-a+1==r['body']['bytes'] and r['response'].startswith('206 ')
            chunks.append((a,(ROOT/r['body']['path']).read_bytes()))
    assert sum(r['kind']=='image' for r in attempts)<=2
    for c in ['BIBLIA','VIENNA']:assert sum(r['candidate']==c and r['kind']=='annotation' for r in attempts)<=2
    discovery=load(OUT/'discovery.json');assert len(discovery['queries'])<=6 and len(discovery['pages'])+len(discovery['unresolved_web_link_attempts'])<=30
    assert load(OUT/'operations.json')[0]['event']=='initial_registration_timing_deviation'
    inv=load(OUT/'biblia_inventory.json');selection=load(OUT/'biblia_sample_selection.json');assert sha(OUT/'biblia_inventory.json')==selection['inventory_sha256']
    selected=sorted(e['path'] for e in inv['entries'] if e['path'].endswith('.xml'))[:2]
    extracted=load(OUT/'extracted_members.json');assert [e['member'] for e in extracted if e['path'].endswith('.xml')]==selected
    assert min(r['started_utc'] for r in attempts if r['kind']=='annotation')>selection['frozen_utc']
    with zipfile.ZipFile(SparseArchive(total,chunks)) as archive:
        info=archive.infolist();assert len(info)==len(inv['entries'])==340
        for z,e in zip(info,inv['entries']):
            assert (z.filename,z.flag_bits,z.compress_type,z.CRC,z.compress_size,z.file_size,z.header_offset)==tuple(e[k] for k in ['path','flags','method','crc32','compressed_bytes','bytes','offset'])
        for e in extracted:
            payload=archive.read(e['member']);assert payload==(ROOT/e['path']).read_bytes();assert len(payload)==e['bytes'] and sha(e['path'])==e['sha256']
    cat=list(csv.DictReader((RAW/'biblia_catalogue.txt').read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'));saved=load(OUT/'catalogue_inventory.json');assert len(cat)==saved['catalogue_rows']==202
    assert {r['filename'] for r in cat}=={Path(p).name for p in selection['eligible']}
    assert sorted([list(x) for x in {(r['library'],r['Shelfmark']) for r in cat}])==saved['shelfmark_pairs'] and len(saved['shelfmark_pairs'])==saved['shelfmarks']==94
    sample=load(OUT/'sample_structure.json')
    for s in sample['samples']:
        dom=minidom.parse(str(ROOT/s['path']));lines=dom.getElementsByTagName('TextLine');assert len(lines)==s['lines'];assert [x.getAttribute('ID') for x in lines]==s['line_ids']
        assert [{k:int(l.getAttribute(k)) for k in ['HPOS','VPOS','WIDTH','HEIGHT']} for l in lines]==s['line_boxes']
        for l,r in zip(lines[:3],s['first_three']):assert ' '.join(x.getAttribute('CONTENT') for x in l.getElementsByTagName('String'))==r['text']
    with Image.open(RAW/'biblia_sample1.jpg') as im:assert list(im.size)==sample['image_size']==[4063,4931];im.verify()
    dom=minidom.parse(str(RAW/'vienna_mets.xml'));pages=[n for n in dom.getElementsByTagNameNS('*','div') if n.getAttribute('TYPE')=='SINGLE_PAGE'];v=load(OUT/'vienna_inventory.json');assert len(pages)==v['exported_pages']==62
    assert sum(n.hasAttribute('ORDERLABEL') for n in pages)==v['physical_order_labels']==0
    files={n.getAttribute('ID'):n for n in dom.getElementsByTagNameNS('*','file')}
    for n,row in zip(pages,v['mapping']):
        assert dict(n.attributes.items())==row['attributes']
        refs=[a.getAttribute('FILEID') for a in n.getElementsByTagNameNS('*','area')]
        assert refs==[f['file_id'] for f in row['files']]
        for ref,s in zip(refs,row['files']):assert files[ref].getElementsByTagNameNS('*','FLocat')[0].getAttributeNS('http://www.w3.org/1999/xlink','href')==s['href']
    assert int(minidom.parse(str(RAW/'vienna_metadata.xml')).getElementsByTagName('nrOfPages')[0].firstChild.data)==v['declared_document_pages']==599
    trees={'sofer':verify_tree(RAW/'sofer_tree.json'),'vienna':verify_tree(ROOT/'data/raw/E038_sources/vienna_tree.json',load(RAW/'vienna_commit.json')['commit']['tree']['sha'])};blobs=0
    for r in attempts:
        if r['url'].startswith('https://raw.githubusercontent.com/') and r['response'].startswith('200 '):
            family='sofer' if '/dstoekl/' in r['url'] else 'vienna';parts=r['url'].split('/');path='/'.join(parts[6:]);assert git_object('blob',(ROOT/r['body']['path']).read_bytes())==trees[family][path]['sha'];blobs+=1
    assert load(RAW/'vienna_commit.json')['sha']==v['current_commit']=='05848594fd0659a02c9d69d07944edc8863679be'
    for c in load(OUT/'readiness.json')['candidates']:
        assert c['acquisition_ready']==all(c['gates'][g]=='pass' for g in ['G1','G2','G4','G5','G6'])==False
        assert c['terminal_interpretation_ready']==all(x=='pass' for x in c['gates'].values())==False
    tests=subprocess.run([sys.executable,'-m','unittest','tests.test_zip_ranges','-v'],cwd=ROOT,capture_output=True,text=True);(OUT/'unit_tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0,tests.stderr
    dump(OUT/'validation.json',dict(status='pass',verified_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hashes=len(prior),http_attempts=len(attempts),downloaded_body_bytes=acq['body_bytes'],zip_members_independently_read=len(extracted),git_blobs_verified=blobs,tests=6,limitations=['Documentary and source-guided visual judgments are not independent paleographic validation.','Initial landing-page metadata preceded completed formal registration; recorded deviation retained.','Partial ZIP reads do not verify advertised full-archive MD5.']))
    print(load(OUT/'validation.json'),flush=True)
if __name__=='__main__':main()
