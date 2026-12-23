from pathlib import Path
import sys,time,collections,bisect
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.corpus.medical_heading_lines import heading_lines
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E672_'+n+'.json')['bindings'])
check_guard('E672_INDEPENDENT_HEADING_QUALIFICATION');assert load('results/E672/v1/QUALIFICATION/independent_audit.json')['all_complete']
p=load('data/metadata/E672_preregistration.json');out=Path('results/E672/v1/SOURCE');out.mkdir(exist_ok=False);data=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();rows=[];start=time.monotonic();complete=True
for row in heading_lines(data,p['body_start_byte']):
    if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds'] or len(rows)>=p['max_lines']:complete=False;break
    rows.append(row)
savegz(out/'all_source_lines.jsonl.gz',rows)
catalog=[dict(heading_index=i,line=r,source_span_overlaps=[],title_contained_WORD_candidates=[]) for i,r in enumerate(x for x in rows if x['is_heading_like'])];ends=[h['line']['end_byte'] for h in catalog];spans_seen=0;overlaps=0
if complete:
    for span in read('results/E651/v1/SOURCE/all_spans.jsonl.gz'):
        assert span['index']==spans_seen;spans_seen+=1;i=bisect.bisect_right(ends,span['start_byte'])
        while i<len(catalog) and catalog[i]['line']['start_byte']<span['end_byte']:
            h=catalog[i];r=h['line'];a=max(r['start_byte'],span['start_byte']);b=min(r['end_byte'],span['end_byte']);parse=r['heading_parse'];inside=span['kind']=='WORD' and parse['title_start_byte'] is not None and parse['title_start_byte']<=span['start_byte']<span['end_byte']<=parse['title_end_byte']
            h['source_span_overlaps'].append(dict(source_span=span,overlap_start_byte=a,overlap_end_byte=b,title_contained_WORD=bool(inside)))
            if inside:h['title_contained_WORD_candidates'].append(span)
            overlaps+=1;i+=1
        if spans_seen%10000==0 and (Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']):complete=False;break
savegz(out/'heading_candidate_catalog.jsonl.gz',catalog)
def counter(values):return dict(sorted(collections.Counter(values).items()))
summary=dict(status='COMPLETE' if complete else 'CENSORED',source_bytes=len(data),body_start_byte=p['body_start_byte'],lines=len(rows),heading_like_lines=len(catalog),regions=counter(r['region'] for r in rows),newlines=counter(r['newline_kind'] for r in rows),marker_classes=counter(h['line']['heading_parse']['marker_class'] for h in catalog),title_WORD_count_distribution=counter(str(len(h['title_contained_WORD_candidates'])) for h in catalog),source_spans_seen=spans_seen,heading_span_overlaps=overlaps,title_WORD_candidates=sum(len(h['title_contained_WORD_candidates']) for h in catalog),no_title_meaning_or_botanical_identity_asserted=True,seconds=time.monotonic()-start)
dump(out/'summary.json',summary);dump(out/'development_exposure.json',dict(source_role='EXTERNAL_DEVELOPMENT_ENTIRE_WORK',raw_source_unchanged=True,source_accuracy_and_item_rights_unresolved=True,no_native_or_protected_exposure=True,no_new_fitting_dictionary=True))
assert sum(x.stat().st_size for x in out.iterdir())<=p['max_artifact_bytes'];print(summary)
