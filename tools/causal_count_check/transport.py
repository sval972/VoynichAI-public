"""A trusted caller must explicitly supply an isolated byte transport. No command execution here."""
from adapter import CLOSE, PARENT, PANELS, require, check


class _Source:
    def __init__(self, read, panels):
        self.read = read
        self.paths = tuple(f'results/E2338/{role}_{tag}.json.gz'
                           for _,tag,_,_ in panels for role in ('producer','auditor'))
        self.pending = {p[2] for p in panels}

    def command(self,*args):
        # Injected function receives a tuple, must return bytes ONLY on exit 0.
        return self.read(('--no-replace-objects','--no-lazy-fetch',*args))

    def entries(self, rev, paths):
        chunks = self.command('ls-tree','-z',rev,'--',*paths).split(b'\0')
        require(chunks.pop()==b'' and len(chunks)==len(paths))
        result={}
        for chunk in chunks:
            meta,path=chunk.decode('ascii').split('\t')
            require(path in paths and path not in result)
            result[path]=tuple(meta.split(' '))
        return result

    def pins(self,rev):
        code=self.entries(rev,('src','tools','experiments/E2338_PAGE_DONOR_BANK.md'))
        pins=[]
        for k in ('src','tools','experiments/E2338_PAGE_DONOR_BANK.md'):
            mode,kind,digest=code[k]
            require((mode,kind)==(('040000','tree') if k in ('src','tools') else ('100644','blob')))
            pins.append(digest)
        return tuple(pins)

    def metadata(self):
        require(self.command('merge-base','--is-ancestor',CLOSE,'HEAD')==b'')
        identity=self.command('log','-1','--no-show-signature','--format=%H %P %T',CLOSE)
        rev,parent,tree=identity.decode('ascii').split()
        require(rev==CLOSE and parent==PARENT)
        return (True,rev,(parent,),tree,self.pins(PARENT),self.pins(CLOSE),
                self.entries(CLOSE,self.paths))

    def once(self,oid):
        self.pending.remove(oid)
        return self.command('cat-file','blob',oid)


def proposed(read):
    try:
        return check(_Source(read,PANELS))
    except BaseException:
        return None
