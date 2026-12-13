"""Validate the nine skills and optionally install them without replacing local edits."""
import argparse, filecmp, os, shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parent
EXPECTED={'campaign-'+s for s in ('studio','fragrance','fine-jewelry','beauty','continuity',
                                  'reference-study','nano-production','gemini-upscale','selects')}

def install(destination,apply=False):
    dirs=sorted(ROOT.glob('campaign-*'))
    if {d.name for d in dirs}!=EXPECTED:
        raise ValueError('Expected all nine campaign skills')
    queue=[]
    for src in dirs:
        if src.is_symlink() or not (src/'SKILL.md').is_file() or not (src/'agents/openai.yaml').is_file():
            raise ValueError('Invalid skill '+src.name)
        dst=destination/src.name
        if dst.is_symlink():
            raise ValueError('Check existing link '+str(dst))
        for f in src.rglob('*'):
            if f.is_symlink():
                raise ValueError('Unexpected link in package')
        if dst.exists():
            if any(not (dst/f.relative_to(src)).is_file() or not filecmp.cmp(f,dst/f.relative_to(src),shallow=False)
                   for f in src.rglob('*') if f.is_file() and not f.name.startswith('.') and '__pycache__' not in f.parts):
                raise FileExistsError('Existing skill differs. Preserve local changes first '+str(dst))
        else:
            queue.append((src,dst))
    if apply:
        destination.mkdir(parents=True,exist_ok=True)
        for src,dst in queue:
            shutil.copytree(src,dst,ignore=shutil.ignore_patterns('.*','__pycache__','*.pyc'))
    return len(queue)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--target',type=Path,default=Path(os.getenv('CODEX_HOME',Path.home()/'.codex'))/'skills')
    p.add_argument('--apply',action='store_true')
    args=p.parse_args()
    print(install(args.target.expanduser(),args.apply),'installed' if args.apply else 'to install, dry run only')
