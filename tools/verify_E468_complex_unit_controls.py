from pathlib import Path
import sys,json,gzip,hashlib,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E468_preregistration.json');f=load('data/metadata/E468_completed_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E468_COMPLEX_UNIT_CONTROLS');assert unicodedata.unidata_version==p['auditor_Unicode_version'];o=Path('results/E468/v1');assert not (o/'independent_complex_unit_audit.json').exists();source=[json.loads(line) for line in gzip.decompress(Path(p['source_records']).read_bytes()).decode('utf8').splitlines()];summary=load(o/'document_summaries.json');assert len(source)==len(summary)==388
def independently_group(word,mode):
    if mode=='CODEPOINT':return list(word)
    offsets=[];i=0
    while i<len(word):
        left=i;i+=1
        if unicodedata.category(word[left])[0]!='M':
            while i<len(word) and unicodedata.category(word[i])[0]=='M':i+=1
        offsets.append([left,i])
    if mode=='BASE_MARK':return [word[a:b] for a,b in offsets]
    output=[];i=0
    while i<len(offsets):
        left,right=offsets[i];i+=1
        while i<len(offsets):
            nleft,nright=offsets[i];first=word[left];following=word[nleft]
            if word[right-1]=='\u094d' and 0x0915<=ord(first)<=0x0939 and unicodedata.category(first)[0]=='L' and 0x0915<=ord(following)<=0x0939 and unicodedata.category(following)[0]=='L':right=nright;i+=1
            else:break
        output.append(word[left:right])
    return output
counts=dict(word_view_reconstructions=0,exact_group_boundaries=0,supplied_key_roundtrips=0)
for i,(original,r) in enumerate(zip(source,summary)):
    body=json.loads(gzip.decompress((o/r['artifact']).read_bytes()).decode('utf8'));words=original['reference_views']['LETTER_RUN_NFC_LOWER'];assert body['member_index']==r['member_index']==original['member_index'] and body['name']==r['name']==original['name'];assert body['literal_base_id']==original['literal_base_id'];assert body['source_words_sha256']==hashlib.sha256(json.dumps(words,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest()
    for mode in ['CODEPOINT','BASE_MARK','DEVANAGARI_VIRAMA']:
        grouped=[independently_group(w,mode) for w in words];key=sorted({unit for row in grouped for unit in row});pack=body['views'][mode];assert pack['key']==key;keymap={unit:j for j,unit in enumerate(key)};encoded=[[keymap[unit] for unit in row] for row in grouped];assert pack['encoded']==encoded;decoded=[''.join(key[idx] for idx in row) for row in encoded];assert decoded==words
        values=dict(multi_codepoint_unit_types=sum(len(unit)>1 for unit in key),multi_codepoint_unit_occurrences=sum(len(unit)>1 for row in grouped for unit in row),words_with_multi_codepoint_units=sum(any(len(unit)>1 for unit in row) for row in grouped),total_units=sum(len(row) for row in grouped),literal_codepoints=sum(len(w) for w in words),single_codepoint_length_constraints_hold=all(len(row)==len(w) for row,w in zip(grouped,words)))
        assert all(pack[k]==v and r['summaries'][mode][k]==v for k,v in values.items());assert r['summaries'][mode]['unit_types']==len(key);counts['word_view_reconstructions']+=len(words);counts['supplied_key_roundtrips']+=len(words);counts['exact_group_boundaries']+=sum(map(len,grouped))
    assert r['words']==len(words)
s=load(o/'summary.json');cohort=[r for r in summary if r['name'] in p['cohort_names']];assert len(cohort)==4 and cohort==s['cohort_rows'];P2=all(r['summaries']['BASE_MARK']['words_with_multi_codepoint_units']>=1 for r in cohort);joined=sum(r['summaries']['DEVANAGARI_VIRAMA']['total_units']<r['summaries']['BASE_MARK']['total_units'] for r in cohort);assert s['P2']==('SUPPORTED_FOUR_METADATA_LEADS_HAVE_COMPLEX_UNITS' if P2 else 'FAIL_OR_UNKNOWN') and s['P3']==('SUPPORTED_JOIN_REDUCTION_AT_LEAST3' if joined>=3 else 'FAIL_OR_UNKNOWN');assert s['cohort_join_reduction_count']==joined and s['total_words']==sum(r['words'] for r in summary);assert s['nonempty_documents']==sum(r['words']>0 for r in summary);assert 'Ran 9 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');verify_bindings(f['bindings']);dump(o/'independent_complex_unit_audit.json',dict(status='pass',documents=388,**counts,producer_Unicode_version=p['producer_Unicode_version'],auditor_Unicode_version=unicodedata.unidata_version,all_actual_group_boundaries_agree_across_versions=True,no_closed_or_native_values=True,supplied_key_not_inferred=True,not_physical_glyphs_paleography_or_language_identification=True));print(load(o/'independent_complex_unit_audit.json'))
