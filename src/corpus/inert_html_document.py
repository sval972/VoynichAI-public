"""Strict documentary decoding and inert HTML text/link inventory.

Never fetches links, executes scripts, normalizes source text or repairs bytes.
Returned text nodes are a derived reading aid, not a browser-visibility claim.
"""
import codecs
import re
from html.parser import HTMLParser


class DocumentNotReady(ValueError):
    pass


def decode_document(body, header_charset=None):
    if not isinstance(body, bytes):
        raise TypeError('Expected immutable raw bytes')
    declarations = []
    if header_charset:
        declarations.append(('HTTP', header_charset))
    for tag in re.findall(rb'<meta\b[^>]*>', body, flags=re.I):
        match = re.search(rb'charset\s*=\s*[\"\']?\s*([A-Za-z0-9._-]+)', tag, flags=re.I)
        if match:
            declarations.append(('HTML_META', match[1].decode('ascii')))
    for tag in re.findall(rb'<\?xml\b[^>]*\?>', body, flags=re.I):
        match = re.search(rb'encoding\s*=\s*[\"\']([A-Za-z0-9._-]+)[\"\']', tag, flags=re.I)
        if match:
            declarations.append(('XML', match[1].decode('ascii')))
    try:
        normalized = [(source, literal, codecs.lookup(literal).name)
                      for source, literal in declarations]
    except LookupError as exc:
        raise DocumentNotReady('Unsupported declared encoding') from exc
    if len({row[2] for row in normalized}) > 1:
        raise DocumentNotReady('Conflicting encoding declarations')
    selected = normalized[0][2] if normalized else 'utf-8'
    try:
        text = body.decode(selected, errors='strict')
    except UnicodeError as exc:
        raise DocumentNotReady('Strict declared/default decoding failed') from exc
    # Some valid codecs have several byte spellings; do not silently rewrite one.
    roundtrip = text.encode(selected, errors='strict') == body
    return dict(text=text, encoding=selected, declarations=normalized,
                raw_bytes_reencode_identically=roundtrip,
                no_source_normalization=True)


class InertParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text_nodes = []
        self.links = []
        self.assets = []
        self._ignored = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag in ('script', 'style'):
            self._ignored.append(tag)
        if tag == 'a' and 'href' in attributes:
            self.links.append(attributes['href'])
        if tag in ('img', 'link', 'script', 'iframe', 'object'):
            self.assets.append(dict(tag=tag, attributes=attributes))

    def handle_endtag(self, tag):
        if tag in self._ignored:
            # HTMLParser treats script/style contents as data; nested malformed
            # ignored elements remain excluded until their corresponding end.
            i = len(self._ignored) - 1 - self._ignored[::-1].index(tag)
            self._ignored.pop(i)

    def handle_data(self, data):
        if not self._ignored:
            self.text_nodes.append(data)


def parse_inert(text):
    parser = InertParser()
    parser.feed(text)
    parser.close()
    return dict(text_nodes=parser.text_nodes, links=parser.links,
                unfetched_assets=parser.assets, source_execution=False,
                text_is_derived_not_browser_visibility=True)
