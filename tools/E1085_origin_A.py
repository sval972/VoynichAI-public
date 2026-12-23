"""Narrow root-relative origin proof A; no request, normalization or body parse."""
import re,urllib.parse
KEYS={'literal_href','literal_supplied_base','parent_index_URL','expected_derived_URL'}
def project(value):
    assert type(value)is dict and set(value)==KEYS
    allowed="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._~:/[]@!$&()*+,;=%-"
    for text in value.values():assert type(text)is str and 0<len(text)<=2048 and text.isascii()and all(c in allowed for c in text)and re.search(r'%(?![0-9A-Fa-f]{2})',text)is None
    base=value['literal_supplied_base'];href=value['literal_href'];expected=value['expected_derived_URL'];assert base==value['parent_index_URL']and base.startswith('https://')
    parsed=urllib.parse.urlsplit(base);assert parsed.scheme=='https'and parsed.netloc in ['blissymbolics.org','www.blissymbolics.org']and parsed.username is None and parsed.password is None and parsed.port is None and not parsed.query and not parsed.fragment
    assert href.startswith('/')and not href.startswith('//')and ':'not in href and all(segment not in ['.','..']for segment in href.split('/'))
    target=urllib.parse.urlsplit(expected);assert expected.startswith('https://')and target.netloc in ['blissymbolics.org','www.blissymbolics.org']and not target.query and not target.fragment and target.username is None and target.password is None and target.port is None
    derived=urllib.parse.urljoin(base,href)
    assert derived=='https://'+parsed.netloc+href
    return dict(literal_supplied_base=base,literal_href=href,parent_index_URL=value['parent_index_URL'],raw_HTTPS_authority=parsed.netloc,derived_URL=derived,expected_derived_URL=expected,proposed_URI_matches=derived==expected,origin_kind='DERIVED_FROM_LITERAL_ROOT_RELATIVE_REFERENCE',percent_decoding_or_source_path_repair=False,new_source_requests=0)
