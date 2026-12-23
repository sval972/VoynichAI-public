from html.parser import HTMLParser
class Collector(HTMLParser):
    def __init__(self,source):
        super().__init__(convert_charrefs=True);self.source=source;self.results=[];self.active=None;self.select=None;self.visible=[];self.ignore=0
    def token(self,tag,attributes):
        line,col=self.getpos();cursor=0
        for n in range(1,line):cursor=self.source.index('\n',cursor)+1
        start=cursor+col;s=self.get_starttag_text();keys=[k for k,v in attributes]
        return {'tag':tag,'start':start,'end':start+len(s),'literal':s,'attributes':[list(a) for a in attributes],'duplicate_attributes':any(keys.count(k)>1 for k in keys)}
    def handle_starttag(self,tag,attributes):
        if tag in ('script','style'):self.ignore+=1
        if tag=='form':
            f=self.token(tag,attributes);f['controls']=[];self.results.append(f);self.active=f;self.select=None
        elif tag in ('input','select','textarea','button') and self.active is not None:
            c=self.token(tag,attributes);c['options']=[];self.active['controls'].append(c)
            if tag=='select':self.select=c
        elif tag=='option' and self.select is not None:self.select['options'].append(self.token(tag,attributes))
    def handle_endtag(self,tag):
        if tag in ('script','style') and self.ignore>0:self.ignore-=1
        if tag=='select':self.select=None
        if tag=='form':self.active=None;self.select=None
    def handle_data(self,s):
        if self.ignore==0:self.visible.append(s)
def reference_analyze(body):
    try:source=body.decode('utf8')
    except UnicodeDecodeError:return {'status':'UTF8_NOT_READY','forms':[],'ready_form_indices':[],'identity':False}
    c=Collector(source);c.feed(source);c.close();identity='Advanced Search returning JSON, XML, and more' in ' '.join(' '.join(c.visible).split());decisions=[]
    for i,form in enumerate(c.results):
        attributes={k:v for k,v in form['attributes']};names=[];fields=[];sorts=[];outputs=[];duplicate=form['duplicate_attributes']
        for control in form['controls']:
            a={k:v for k,v in control['attributes']};name=a.get('name');names.append(name);duplicate=duplicate or control['duplicate_attributes']
            if name=='output':outputs.append(a.get('value'))
            for option in control['options']:
                duplicate=duplicate or option['duplicate_attributes'];v={k:v for k,v in option['attributes']}.get('value')
                if name=='fl[]' and v not in fields:fields.append(v)
                if name=='sort[]' and v not in sorts:sorts.append(v)
        action=attributes.get('action');method=(attributes.get('method') or 'get').lower()
        good=identity and not duplicate and all(n in names for n in ['q','fl[]','sort[]','rows','page','output']) and all(n in fields for n in ['identifier','title','date','year','volume','creator','mediatype']) and 'identifier asc' in sorts and 'json' in outputs and method=='get' and action in ('/advancedsearch.php','advancedsearch.php','https://archive.org/advancedsearch.php')
        decisions.append(dict(form_index=i,ready=bool(good),action_literal=action,method=method,names=names,field_option_values=sorted(x for x in fields if x is not None),sort_option_values=sorted(x for x in sorts if x is not None),output_values=outputs,duplicate_attributes=bool(duplicate)))
    return dict(status='INERT_FORM_INVENTORY_ONLY',forms=c.results,form_decisions=decisions,ready_form_indices=[i for i,d in enumerate(decisions) if d['ready']],identity=identity)
