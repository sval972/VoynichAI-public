from pathlib import Path
import sys,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E672_independent_lines import verify_lines
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','source_freeze']:verify_bindings(load('data/metadata/E672_'+n+'.json')['bindings'])
check_guard('E672_MEDICAL_HEADING_SOURCE');out=Path('results/E672/v1/SOURCE');s=load(out/'summary.json');assert s['status']=='COMPLETE';p=load('data/metadata/E672_preregistration.json');data=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();lines=list(read(out/'all_source_lines.jsonl.gz'));verify_lines(data,p['body_start_byte'],lines)
heads=[r for r in lines if r['region']=='BODY' and r['raw_utf8_text'].startswith('###')];cat=list(read(out/'heading_candidate_catalog.jsonl.gz'));assert len(heads)==len(cat)
byline={r['line_index']:[] for r in heads};headidx=[r['line_index'] for r in heads];pos=0;count=0;overlap=0;start=time.monotonic()
for span in read('results/E651/v1/SOURCE/all_spans.jsonl.gz'):
    assert span['index']==count and data[span['start_byte']:span['end_byte']].decode('utf8')==span['text'];count+=1
    while pos<len(lines) and lines[pos]['end_byte']<=span['start_byte']:pos+=1
    j=pos
    while j<len(lines) and lines[j]['start_byte']<span['end_byte']:
        if j in byline:byline[j].append(span)
        j+=1
    if count%10000==0 and time.monotonic()-start>600:raise TimeoutError('Source audit cap')
titlewords=0
for i,(r,h) in enumerate(zip(heads,cat,strict=True)):
    assert h['heading_index']==i and h['line']==r;parse=r['heading_parse'];expected=[];words=[]
    for span in byline[r['line_index']]:
        inside=span['kind']=='WORD' and parse['title_start_byte'] is not None and span['start_byte']>=parse['title_start_byte'] and span['end_byte']<=parse['title_end_byte']
        expected.append(dict(source_span=span,overlap_start_byte=max(span['start_byte'],r['start_byte']),overlap_end_byte=min(span['end_byte'],r['end_byte']),title_contained_WORD=bool(inside)))
        if inside:words.append(span)
    assert expected==h['source_span_overlaps'] and words==h['title_contained_WORD_candidates'];overlap+=len(expected);titlewords+=len(words)
def counter(values):return dict(sorted(collections.Counter(values).items()))
assert s['source_bytes']==len(data) and s['lines']==len(lines) and s['heading_like_lines']==len(cat) and s['regions']==counter(r['region'] for r in lines) and s['newlines']==counter(r['newline_kind'] for r in lines) and s['marker_classes']==counter(h['line']['heading_parse']['marker_class'] for h in cat) and s['title_WORD_count_distribution']==counter(str(len(h['title_contained_WORD_candidates'])) for h in cat) and s['source_spans_seen']==count==763320 and s['heading_span_overlaps']==overlap and s['title_WORD_candidates']==titlewords
dump(out/'independent_audit.json',dict(all_complete=True,lines=len(lines),heading_like_lines=len(cat),all_original_bytes_reconstructed=len(data),old_spans_replayed=count,heading_overlaps=overlap,title_WORD_candidates=titlewords,no_line_index_producer_import=True,P1='PASS',P2='PASS',P3='PASS',no_automatic_semantic_name_certification=True,seconds=time.monotonic()-start));print(dict(lines=len(lines),headings=len(cat),title_words=titlewords))
