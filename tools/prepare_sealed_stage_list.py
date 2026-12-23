"""Create an exact local Git pathspec from a verified new-scope seal.

Does not invoke Git, overwrite receipts, stage broad directories or alter sources.
Pass mutable indices explicitly; inspect their diff before committing.
"""
from pathlib import Path
import argparse,hashlib,json,re

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('scope')
    parser.add_argument('--include',action='append',default=[])
    args=parser.parse_args()
    if not re.fullmatch(r'(?:E|LR|OP)[0-9]{3,}',args.scope):raise ValueError('Exact scope ID required')
    root=Path(__file__).resolve().parents[1]
    manifest_path=f'results/{args.scope}/report_artifact_manifest.json'
    manifest=json.loads((root/manifest_path).read_text(encoding='utf-8'))
    if manifest['status']!='pass':raise ValueError('Seal did not pass')
    paths=set(manifest['tracked_artifact_paths'])|set(args.include)|{manifest_path}
    for relative in paths:
        target=(root/relative).resolve()
        if not target.is_relative_to(root) or not target.is_file():raise ValueError(relative)
        if '\0' in relative or relative.startswith(('/',':')):raise ValueError(relative)
        if relative in manifest['hashes'] and hashlib.sha256(target.read_bytes()).hexdigest()!=manifest['hashes'][relative]:
            raise ValueError('Sealed file changed: '+relative)
    destination=root/f'logs/{args.scope}_pathspec.bin'
    with destination.open('xb') as f:
        f.write(b'\0'.join(p.encode('utf-8') for p in sorted(paths))+b'\0')
    print(json.dumps(dict(path=destination.relative_to(root).as_posix(),exact_paths=len(paths),
                         sealed_hashes_verified=len(manifest['hashes']),git_mutations=False)))

if __name__=='__main__':main()
