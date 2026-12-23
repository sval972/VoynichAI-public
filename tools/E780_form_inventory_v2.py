from html.parser import HTMLParser
REQUIRED={'q','fl[]','sort[]','rows','page','output'}
FIELDS={'identifier','title','date','year','volume','creator','mediatype'}
class FormInventory(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True);self.text=text;self.line_starts=[0]+[i+1 for i,x in enumerate(text) if x=='\n'];self.forms=[];self.current_form=None;self.current_select=None;self.parts=[];self.suppressed=0
    def source_position(self):
        line,col=self.getpos();return self.line_starts[line-1]+col
    def record(self,tag,attrs):
        start=self.source_position();raw=self.get_starttag_text();names=[a for a,b in attrs]
        return dict(tag=tag,start=start,end=start+len(raw),literal=raw,attributes=[list(x) for x in attrs],duplicate_attributes=len(names)!=len(set(names)))
    def handle_starttag(self,tag,attrs):
        if tag in ['script','style']:self.suppressed+=1
        if tag=='form':
            row=self.record(tag,attrs);row['controls']=[];self.forms.append(row);self.current_form=row;self.current_select=None
        elif self.current_form is not None and tag in ['input','select','textarea','button']:
            row=self.record(tag,attrs);row['options']=[];self.current_form['controls'].append(row)
            if tag=='select':self.current_select=row
        elif tag=='option' and self.current_select is not None:self.current_select['options'].append(self.record(tag,attrs))
    def handle_endtag(self,tag):
        if tag in ['script','style'] and self.suppressed:self.suppressed-=1
        if tag=='select':self.current_select=None
        if tag=='form':self.current_form=None;self.current_select=None
    def handle_data(self,data):
        if not self.suppressed:self.parts.append(data)
def analyze(body):
    try:text=body.decode('utf8')
    except UnicodeDecodeError:return dict(status='UTF8_NOT_READY',forms=[],ready_form_indices=[],identity=False)
    p=FormInventory(text);p.feed(text);p.close();context=' '.join(' '.join(p.parts).split());identity='Advanced Search returning JSON, XML, and more' in context
    decisions=[]
    for i,f in enumerate(p.forms):
        attrs=dict(f['attributes']);controls=f['controls'];names=[];field_values=set();sort_values=set();outputs=[];duplicate=f['duplicate_attributes']
        for c in controls:
            a=dict(c['attributes']);name=a.get('name');names.append(name);duplicate=duplicate or c['duplicate_attributes']
            if name=='output':outputs.append(a.get('value'))
            for option in c['options']:
                duplicate=duplicate or option['duplicate_attributes'];v=dict(option['attributes']).get('value')
                if name=='fl[]':field_values.add(v)
                if name=='sort[]':sort_values.add(v)
        action=attrs.get('action');method=(attrs.get('method') or 'get').casefold()
        ready=identity and not duplicate and REQUIRED<=set(names) and FIELDS<=field_values and 'identifier asc' in sort_values and 'json' in outputs and method=='get' and action in ['/advancedsearch.php','advancedsearch.php','https://archive.org/advancedsearch.php']
        decisions.append(dict(form_index=i,ready=bool(ready),action_literal=action,method=method,names=names,field_option_values=sorted(v for v in field_values if v is not None),sort_option_values=sorted(v for v in sort_values if v is not None),output_values=outputs,duplicate_attributes=bool(duplicate)))
    return dict(status='INERT_FORM_INVENTORY_ONLY',forms=p.forms,form_decisions=decisions,ready_form_indices=[d['form_index'] for d in decisions if d['ready']],identity=identity)
