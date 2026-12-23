from pathlib import Path
import sys,re,html
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E466_preregistration.json');f=load('data/metadata/E466_completed_outputs_binding_v2.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E466_duplicate_correction_v2.json')['bindings']);verify_bindings(f['bindings']);check_guard('E466_PERIOD_CANDIDATES_V2');o=Path('results/E466/v2');assert not (o/'independent_metadata_audit.json').exists();text=Path(p['catalog_path']).read_bytes().decode('utf8');lists=re.findall(r'<ul\s+class="ul_documents"\s*>(.*?)</ul>',text,re.S);fragments=[v for body in lists for v in re.findall(r'<li\s*>(.*?)</li>',body,re.S)];actual=load(o/'complete_metadata_ledger.json');assert len(actual)==len(fragments);rows=[]
def field(fragment,name):
    found=re.findall(r'<span\s+class="'+name+r'"\s*>(.*?)</span>',fragment,re.S);return ''.join(html.unescape(re.sub(r'<[^>]+>','',v)) for v in found)
def date_parse(text):
    date=text.strip();qual=None
    if date.startswith('ca. '):qual='ca.';date=date[4:]
    elif date.startswith('circa '):qual='circa';date=date[6:]
    pair=None
    if len(date)==4 and date.isdigit():pair=[int(date),int(date)]
    elif date.startswith('between '):
        bits=date[8:].split(' and ')
        if len(bits)==2 and all(len(v)==4 and v.isdigit() for v in bits):pair=list(map(int,bits))
    elif '-' in date or '–' in date:
        bits=date.replace('–','-').split('-')
        if len(bits)==2 and all(len(v)==4 and v.isdigit() for v in bits):pair=list(map(int,bits))
    elif date.endswith(' century'):
        head=date[:-8];suffix=head[-2:];number=head[:-2]
        if suffix in ['st','nd','rd','th'] and number.isdigit() and len(number)<=2 and int(number)>=1:n=int(number);pair=[(n-1)*100+1,n*100]
    if pair and pair[0]<=pair[1]:return dict(status='parsed',interval=pair,qualifier=qual)
    return dict(status='UNKNOWN_DATE_FORMAT',interval=None,qualifier=qual)
for ordinal,(fragment,a) in enumerate(zip(fragments,actual)):
    identifier=field(fragment,'item-id');origin=field(fragment,'item-origin');trim=origin[1:-1] if origin.startswith('(') and origin.endswith(')') else origin;parts=trim.split(', ',2);place=parts[0] if parts else '';date=parts[1] if len(parts)>=2 else '';dp=date_parse(date);geo=bool(re.search(r'\bIndia\b|\bNepal\b',place,re.I));eligible=geo and dp['interval'] is not None and dp['interval'][0]>=1250 and dp['interval'][1]<=1650;status='PERIOD_PLACE_CANDIDATE' if eligible else ('UNKNOWN_DATE' if geo and dp['interval'] is None else 'EXCLUDED_PLACE_OR_PERIOD');hrefs=[html.unescape(v) for v in re.findall(r'<a\s+href="([^"]+)"',fragment)];tei=[v for v in hrefs if v.endswith('_TEI.xml')];browse=[v for v in hrefs if '/Data/0001/html/' in v and v.endswith('.html')];assert len(tei)==len(browse)==1 and all(v.startswith('/') for v in tei+browse);expected=dict(source_ordinal=ordinal,item_id_text=identifier,origin_text=origin,place_field=place,date_field=date,date_parse=dp,geographic_candidate=geo,eligible=eligible,status=status,browse_url='https://openn.library.upenn.edu'+browse[0],tei_url='https://openn.library.upenn.edu'+tei[0]);assert a==expected;rows.append(expected)
assert len(set(r['source_ordinal'] for r in rows))==len(rows);selected=[r for r in rows if r['eligible']][:3];assert selected==load(o/'first_period_place_candidates.json');s=load(o/'summary.json');assert s['records']==len(rows) and s['period_place_candidates']==sum(r['eligible'] for r in rows) and s['selected_for_later_metadata_lookup']==len(selected) and s['unknown_geographic_dates']==sum(r['status']=='UNKNOWN_DATE' for r in rows);assert s['P2']==('SUPPORTED_CANDIDATE_METADATA_AVAILABLE' if selected else 'NOT_READY');assert 'Ran 9 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');verify_bindings(f['bindings']);dump(o/'independent_metadata_audit.json',dict(status='pass',complete_rows=len(rows),period_place_candidates=s['period_place_candidates'],selected=len(selected),all_source_rows_dates_links_and_exclusions_independently_equal=True,no_titles_script_or_native_features_used=True,source_estimates_not_independent_chronology=True));print(load(o/'independent_metadata_audit.json'))
