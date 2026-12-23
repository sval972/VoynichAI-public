"""UTF-8 XML text/path preservation without external document/entity loading."""
import xml.etree.ElementTree as ET

def parse_traced_xml(raw):
    text=raw.decode('utf-8-sig')
    if '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper():raise ValueError('External/declaration-bearing XML not admitted')
    root=ET.fromstring(text);ledger=[]
    def visit(element,path):
        if element.text is not None:ledger.append(dict(path=path,kind='text',value=element.text))
        for i,child in enumerate(element):
            cp=path+'/'+child.tag+'['+str(i)+']';visit(child,cp)
            if child.tail is not None:ledger.append(dict(path=cp,kind='tail',value=child.tail))
    visit(root,'/'+root.tag+'[0]')
    return root,ledger

def parse_wadl(raw):
    root,ledger=parse_traced_xml(raw)
    namespaces=('http://wadl.dev.java.net/2009/02','http://research.sun.com/wadl/2006/10')
    if root.tag not in ['{'+n+'}application' for n in namespaces]:raise ValueError('WADL application root required')
    namespace=root.tag.split('}')[0]+'}';resources=[]
    def visit(node,base,segments):
        current=segments+[node.get('path','')]
        methods=[dict(name=m.get('name'),attributes=dict(m.attrib),
            docs=[''.join(d.itertext()) for d in m.findall(namespace+'doc')]) for m in node.findall(namespace+'method')]
        resources.append(dict(base=base,path_segments=current,
            joined_path='/'.join(p.strip('/') for p in current if p),attributes=dict(node.attrib),methods=methods,
            docs=[''.join(d.itertext()) for d in node.findall(namespace+'doc')]))
        for child in node.findall(namespace+'resource'):visit(child,base,current)
    bases=[]
    for container in root.findall(namespace+'resources'):
        base=container.get('base');bases.append(base)
        for node in container.findall(namespace+'resource'):visit(node,base,[])
    candidates=[r for r in resources if r['joined_path'].endswith('/fullTextXML') and any(m['name']=='GET' for m in r['methods'])]
    return dict(root_tag=root.tag,bases=bases,resources=resources,text_nodes=ledger,
        fulltext_xml_candidates=candidates,
        route_status='UNIQUE_DECLARATION' if len(candidates)==1 else 'NOTREADY',
        no_external_resource_fetched=True)
