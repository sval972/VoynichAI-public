"""Installed-HTTPResponse read1 adapter; error fragments are separate from entity bytes."""
from pathlib import Path
from hashlib import sha256
from http.client import HTTPResponse, IncompleteRead
from urllib.error import HTTPError
import json
from src.corpus.retained_transfer import retain_stream,ROOT

def exception_graph(error):
    queue=[error];ids={id(error):0};nodes=[]
    for current in queue:
        links={}
        for name in ('__cause__','__context__'):
            other=getattr(current,name,None)
            if other is None:links[name]=None
            else:
                if id(other) not in ids:ids[id(other)]=len(queue);queue.append(other)
                links[name]=ids[id(other)]
        partial=getattr(current,'partial',None)
        nodes.append(dict(index=ids[id(current)],module=type(current).__module__,type=type(current).__name__,
            message=str(current),links=links,
            partial_hex=partial.hex() if isinstance(partial,bytes) else None,
            partial_bytes=len(partial) if isinstance(partial,bytes) else None,
            partial_sha256=sha256(partial).hexdigest() if isinstance(partial,bytes) else None,
            fragment_role='UNCLASSIFIED_ERROR_FRAGMENT_NOT_AUTOMATIC_ENTITY_DATA'))
    return dict(root=0,nodes=nodes)

class EntityRead1:
    def __init__(self,response):
        base=response if isinstance(response,HTTPResponse) else response.fp if isinstance(response,HTTPError) else None
        if not isinstance(base,HTTPResponse):raise TypeError('Qualified HTTPResponse or HTTPError wrapping one required')
        self.response=base;self.graphs=[];self.normalized_incomplete_reads=0
    def read(self,n):
        try:return self.response.read1(n)
        except IncompleteRead as error:
            self.graphs.append(exception_graph(error));self.normalized_incomplete_reads+=1
            # read1 framing failures can contain CR/LF, not returned entity data.
            raise IncompleteRead(b'',getattr(error,'expected',None)) from error
        except Exception as error:
            self.graphs.append(exception_graph(error));raise

def retain_http_entity(response,destination,*,byte_cap,expected_length,chunk_size=65536):
    path=Path(destination).resolve();graph_path=Path(str(path)+'.errors.json')
    if not path.is_relative_to(ROOT):raise ValueError('Outside project')
    if path.exists() or graph_path.exists():raise FileExistsError('Preserve existing body/graph')
    reader=EntityRead1(response)
    result=retain_stream(reader,path,byte_cap,chunk_size,expected_length)
    # Writes occur outside retain_stream's read-error catch; failures propagate.
    with graph_path.open('x',encoding='utf8') as f:
        f.write(json.dumps(dict(graphs=reader.graphs),ensure_ascii=False,indent=2)+'\n')
    result.update(read_api='HTTPResponse.read1',normalized_incomplete_reads=reader.normalized_incomplete_reads,
        error_graph_path=graph_path.relative_to(ROOT).as_posix(),
        error_graph_sha256=sha256(graph_path.read_bytes()).hexdigest(),
        unclassified_error_fragments_appended_to_entity=False,
        strict_wire_framing_validation_claimed=False)
    return result
