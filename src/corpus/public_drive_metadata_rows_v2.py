"""Read metadata from explicit document rows; never run page scripts or fetch assets."""
from html.parser import HTMLParser
import re

VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
ID=re.compile(r'[A-Za-z0-9_-]{10,128}')
FOLIO=re.compile(r'(?<![A-Za-z0-9])(?:f(?:olio)?[ _.\-]*)?0*([1-9][0-9]*)([rv])([1-9][0-9]*)?(?![A-Za-z0-9])',re.IGNORECASE)

def folio_tokens(text):
    return [dict(raw_token=m.group(0),derived_page='f'+str(int(m.group(1)))+m.group(2).lower()+(m.group(3) or ''),rule='EXPLICIT_FILENAME_METADATA_CASE_PREFIX_ZERO_PADDING_POLICY_NOT_SOURCE_REWRITE') for m in FOLIO.finditer(text)]

class MetadataRows(HTMLParser):
    def __init__(self,max_rows=2000):super().__init__(convert_charrefs=True);self.stack=[];self.current=None;self.capture=None;self.rows=[];self.max_rows=max_rows;self.name_cell_depth=None
    def handle_starttag(self,tag,attrs):
        pairs=list(attrs);a=dict(attrs);depth=len(self.stack)+1
        if a.get('role')=='row' and a.get('data-target')=='doc':
            if self.current is not None:self.current['errors'].append('NESTED_DOCUMENT_ROW')
            else:self.current=dict(depth=depth,ids=[],names=[],errors=[],source_row_start_tag=self.get_starttag_text())
        if self.current is not None:
            if a.get('data-column-id')=='16':self.name_cell_depth=depth
            ids=[v for k,v in pairs if k=='data-id']
            if len(ids)>1:self.current['errors'].append('DUPLICATE_ID_ATTRIBUTE')
            self.current['ids'].extend(ids)
            if self.name_cell_depth is not None and 'JxSEve' in a.get('class','').split():
                labels=[v for k,v in pairs if k=='aria-label']
                if len(labels)!=1 or not isinstance(labels[0],str):self.current['errors'].append('AMBIGUOUS_NAME_ATTRIBUTE')
                else:
                    if self.capture is not None:self.current['errors'].append('NESTED_NAME_NODES')
                    record=dict(depth=depth,aria_label=labels[0],text=[],raw_start_tag=self.get_starttag_text(),closed=False);self.current['names'].append(record);self.capture=record
        if tag not in VOID:self.stack.append(tag)
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:self.handle_endtag(tag)
    def handle_data(self,data):
        if self.capture is not None:self.capture['text'].append(data)
    def handle_endtag(self,tag):
        if tag in VOID:return
        if tag not in self.stack:return
        if self.stack[-1]!=tag and self.current is not None:self.current['errors'].append('MISMATCHED_ROW_MARKUP')
        index=len(self.stack)-1-self.stack[::-1].index(tag)
        if self.capture is not None and self.capture['depth']>=index+1:self.capture['closed']=True;self.capture=None
        if self.current is not None and self.current['depth']>=index+1:self.finish_row()
        if self.name_cell_depth is not None and self.name_cell_depth>=index+1:self.name_cell_depth=None
        self.stack=self.stack[:index]
    def finish_row(self):
        row=self.current;ids=set(row['ids']);errors=list(row['errors'])
        if len(ids)!=1 or any(not isinstance(v,str) or ID.fullmatch(v) is None for v in ids):errors.append('NO_UNIQUE_EXPLICIT_DOCUMENT_ID')
        if len(row['names'])!=1 or any(not n['closed'] for n in row['names']):errors.append('NO_UNIQUE_CLOSED_NAME_NODE')
        result=dict(status='REFUSED_METADATA_ROW' if errors else 'SAFE_OBSERVED_DOCUMENT_METADATA',errors=errors,explicit_id_values=sorted(ids,key=str),source_row_start_tag=row['source_row_start_tag'],raw_name_nodes=row['names'])
        if not errors:
            name=row['names'][0];text=''.join(name['text']);label=name['aria_label'];tokens=folio_tokens(text)+folio_tokens(label);pages=sorted({t['derived_page'] for t in tokens});result.update(doc_id=next(iter(ids)),raw_name_text=text,raw_aria_label=label,kind='FOLDER_LABEL' if label.endswith((' Shared folder',' Folder')) else 'NONFOLDER_ROW_FORMAT_UNVERIFIED',metadata_folio_tokens=tokens,derived_pages=pages,f1r_identity_candidate=len(pages)==1 and pages[0]=='f1r',identity_scope='METADATA_CANDIDATE_ONLY_NO_FILE_OR_FRAME_ADMISSION')
        self.rows.append(result)
        if len(self.rows)>self.max_rows:raise ValueError('Observed document row bound exceeded')
        self.current=None;self.capture=None;self.name_cell_depth=None
    def close(self):
        super().close()
        if self.current is not None:self.current['errors'].append('UNCLOSED_DOCUMENT_ROW');self.finish_row()

def parse(text):
    if type(text) is not str or len(text)>4194304:raise ValueError('Bounded literal metadata HTML required')
    parser=MetadataRows();parser.feed(text);parser.close();return parser.rows
