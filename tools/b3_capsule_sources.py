"""Assemble source-only dependencies without shipping unused native-study entry points.

Keep full reviewed modules. For shared libraries follow named declarations, module
attributes and assignment aliases. Each supplemental declaration is copied verbatim
at its original line. The local run always imports the pinned, unabridged files.
"""
import ast
from collections import defaultdict
from functools import lru_cache
from pathlib import Path


@lru_cache(None)
def path(mod):
    p=Path(*mod.split(".")).with_suffix(".py")
    return p if mod.startswith(("tools.","src.")) and p.is_file() else None


@lru_cache(None)
def module(mod):
    raw=path(mod).read_bytes()
    lines=raw.splitlines(keepends=True)
    nodes=ast.parse(raw.decode("utf-8-sig")).body
    symbols={}
    for n in nodes:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
            symbols[n.name]=(n,None)
        elif isinstance(n,ast.Assign):
            for target in n.targets:
                names=target.elts if isinstance(target,(ast.List,ast.Tuple)) else [target]
                values=n.value.elts if isinstance(n.value,(ast.Tuple,ast.List)) and len(names)>1 else [n.value]*len(names)
                for name,val in zip(names,values):
                    if isinstance(name,ast.Name):
                        symbols[name.id]=(n,val)
        elif isinstance(n,(ast.ImportFrom,ast.Import)):
            for alias in n.names:
                name=alias.asname or alias.name.split(".")[0]
                route=alias.name if isinstance(n,ast.Import) else n.module+"."+alias.name
                symbols[name]=(n,route)
    return lines,nodes,symbols


def chain(n):
    if isinstance(n,ast.Name):
        return (n.id,)
    if isinstance(n,ast.Attribute):
        base=chain(n.value)
        return (*base,n.attr) if base else ()
    return ()


def collect(complete, extra_roots):
    keep=defaultdict(set)
    seen=set()
    def route(qualified,tail=()):
        parts=qualified.split(".")
        for i in range(len(parts),0,-1):
            mod=".".join(parts[:i])
            if path(mod):
                keep[mod]
                remaining=(*parts[i:],*tail)
                if remaining:
                    request(mod,remaining)
                return
    def inspect(mod,n):
        localimports={}
        for obj in ast.walk(n):
            if isinstance(obj,ast.ImportFrom):
                for alias in obj.names:
                    key=alias.asname or alias.name
                    localimports[key]=obj.module+"."+alias.name
                    route(localimports[key])
        def visit(obj):
            parts=chain(obj)
            if parts:
                if parts[0] in localimports:
                    route(localimports[parts[0]],parts[1:])
                else:
                    request(mod,parts)
                return
            for child in ast.iter_child_nodes(obj):
                visit(child)
        visit(n)
    def add(mod,n):
        if n not in keep[mod]:
            keep[mod].add(n)
            if isinstance(n,(ast.ImportFrom,ast.Import)):
                if isinstance(n,ast.ImportFrom):
                    for alias in n.names:
                        route(n.module+"."+alias.name)
            else:
                inspect(mod,n)
    def request(mod,parts):
        key=(mod,parts)
        if key in seen:
            return
        seen.add(key)
        target=module(mod)[2].get(parts[0])
        if target is None:
            return
        n,alias=target
        add(mod,n)
        if isinstance(alias,str):
            route(alias,parts[1:])
        elif alias is not None and len(parts)>1 and chain(alias):
            request(mod,(*chain(alias),*parts[1:]))
    for mod in complete:
        for n in module(mod)[1]:
            add(mod,n)
    for mod,names in extra_roots.items():
        for name in names:
            request(mod,tuple(name.split(".")))
    files={}; ranges={}
    for mod,chosen in sorted(keep.items()):
        p=path(mod)
        if mod in complete:
            files[p.as_posix()]=p.read_bytes()
            continue
        lines,nodes,_=module(mod)
        bounds=sorted((min([n.lineno,*[d.lineno for d in getattr(n,"decorator_list",())]]),n.end_lineno) for n in chosen)
        included={i for start,stop in bounds for i in range(start,stop+1)}
        # Separate statements can share a source line; whole-line copying then
        # preserves both expressions, so import-smoke-test the assembled package.
        files[p.as_posix()]=b"".join(line if i in included else b"\n" for i,line in enumerate(lines,1)).rstrip()+b"\n"
        ranges[p.as_posix()]=bounds
    return files,ranges
