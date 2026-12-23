"""Source-preserving JATS identity/text trace; records external DTD but never loads it."""
from xml.parsers import expat
import xml.etree.ElementTree as ET

def local(tag):return tag.rsplit('}',1)[-1]
def children(element,name):return [c for c in element if local(c.tag)==name]
def one(element,name):
    values=children(element,name)
    if len(values)!=1:raise ValueError('Exactly one '+name+' required')
    return values[0]
def text(element):return ''.join(element.itertext())

def parse_jats(raw):
    decoded=raw.decode('utf-8-sig');declarations=[];guard=expat.ParserCreate()
    guard.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)
    def doctype(name,system,public,internal):
        declarations.append(dict(name=name,system_id=system,public_id=public,internal_subset=bool(internal)))
        if internal:raise ValueError('Internal DTD subset not admitted')
    def entity(*args):raise ValueError('Entity declarations/resolution not admitted')
    guard.StartDoctypeDeclHandler=doctype;guard.EntityDeclHandler=entity;guard.ExternalEntityRefHandler=entity
    guard.Parse(decoded,True)
    root=ET.fromstring(decoded)
    if local(root.tag)!='article':raise ValueError('JATS article root required')
    front=one(root,'front');meta=one(front,'article-meta');title=text(one(one(meta,'title-group'),'article-title'))
    ids=[dict(attributes=dict(e.attrib),value=text(e)) for e in children(meta,'article-id')]
    authors=[]
    for group in children(meta,'contrib-group'):
        for contributor in children(group,'contrib'):
            if contributor.get('contrib-type')!='author':continue
            names=children(contributor,'name')
            authors.append(dict(attributes=dict(contributor.attrib),raw_text=text(contributor),
                surnames=[text(n) for name in names for n in children(name,'surname')],
                given_names=[text(n) for name in names for n in children(name,'given-names')]))
    licenses=[dict(attributes=dict(e.attrib),value=text(e)) for e in meta.iter() if local(e.tag)=='license']
    copyright_statements=[text(e) for e in meta.iter() if local(e.tag)=='copyright-statement']
    dates=[dict(attributes=dict(e.attrib),value=text(e)) for e in children(meta,'pub-date')]
    nodes=[];elements=[];paragraphs=[];sections=[];figures=[]
    def visit(element,path):
        elements.append(dict(path=path,tag=element.tag,attributes=dict(element.attrib)))
        kind=local(element.tag)
        if kind=='p':paragraphs.append(dict(path=path,value=text(element)))
        if kind=='sec':sections.append(dict(path=path,id=element.get('id'),titles=[text(c) for c in children(element,'title')]))
        if kind=='fig':figures.append(dict(path=path,id=element.get('id'),labels=[text(c) for c in children(element,'label')],captions=[text(c) for c in children(element,'caption')]))
        if element.text is not None:nodes.append(dict(path=path,kind='text',value=element.text))
        for i,child in enumerate(element):
            cp=path+'/'+child.tag+'['+str(i)+']';visit(child,cp)
            if child.tail is not None:nodes.append(dict(path=cp,kind='tail',value=child.tail))
    visit(root,'/'+root.tag+'[0]')
    return dict(root_tag=root.tag,doctype_declarations=declarations,title=title,
        article_ids=ids,authors=authors,licenses=licenses,copyright_statements=copyright_statements,
        publication_dates=dates,elements=elements,text_nodes=nodes,paragraphs=paragraphs,sections=sections,figures=figures,
        external_entities_or_documents_loaded=False)

def identity_matches(parsed,pmcid,doi,title):
    actual_pmc=[];actual_doi=[]
    for r in parsed['article_ids']:
        kind=r['attributes'].get('pub-id-type');value=r['value'].strip()
        if kind in ('pmc','pmcid'):actual_pmc.append(value.upper() if value.upper().startswith('PMC') else 'PMC'+value)
        if kind=='doi':actual_doi.append(value.casefold())
    normalize=lambda s:' '.join(s.replace('\u2013','-').split())
    return pmcid in actual_pmc and doi.casefold() in actual_doi and normalize(parsed['title'])==normalize(title)
