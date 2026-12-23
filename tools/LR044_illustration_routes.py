from html.parser import HTMLParser
from urllib.parse import urljoin,urlparse
class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.text=[];self.images=[];self.hidden=0
    def handle_starttag(self,tag,attrs):
        if tag in ['script','style']:self.hidden+=1
        if tag=='img':
            a=dict(attrs);self.images.append(dict(image_index=len(self.images),attributes=a,preceding_text=' '.join(' '.join(self.text).split())[-1600:]))
    def handle_endtag(self,tag):
        if tag in ['script','style']:self.hidden=max(0,self.hidden-1)
    def handle_data(self,text):
        if not self.hidden:self.text.append(text)
def routes(html,base):
    p=Parser();p.feed(html);selected=[]
    for purpose in ['minim','compression']:
        match=None
        for im in p.images:
            if purpose not in im['preceding_text'].lower() or any(s['image_index']==im['image_index'] for s in selected):continue
            src=im['attributes'].get('src','');url=urljoin(base,src);u=urlparse(url)
            if u.scheme!='https' or u.hostname!='sites.exeter.ac.uk' or not u.path.lower().endswith(('.jpg','.jpeg','.png','.webp')):continue
            match=dict(purpose=purpose,url=url,**im);break
        if match:selected.append(match)
    return dict(all_img_tags=p.images,selected=selected,source_adjacency_not_depicted_content=True)
