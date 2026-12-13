"""Build a verified ZIP from local selections. Use --with-8k for matched pairs."""
import argparse, hashlib, json, os, re, tempfile, zipfile
from pathlib import Path
from PIL import Image

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def pack(folder,selection,output,expected,with_8k):
    rows=json.loads(selection.read_text(encoding='utf-8'))
    require(len(set(r['file'] for r in rows))==len(rows),'Multiple verdicts for the same file')
    selected=[r for r in rows if r['status']=='select']
    require(len(selected)==expected and expected>0,'Wrong number of selected photographs')
    require(not output.exists(),'Choose a fresh ZIP name')
    files={}
    hashes=set()
    ids=set()
    for row in selected:
        name=row['file']
        require(re.fullmatch(r'[A-Za-z0-9_-]{1,48}\.(?:jpg|jpeg|png|webp)',name,re.I),'Use safe filenames')
        k=Path(name).stem
        require(k.casefold() not in ids,'Duplicate take ID')
        ids.add(k.casefold())
        original=folder/'2K'/name
        require(not original.is_symlink() and sha(original)==row['sha256'],'Source differs from selected file')
        layers=['2K','8K'] if with_8k else ['2K']
        for layer in layers:
            fp=original
            expected_hash=row['sha256']
            if layer=='8K':
                receipt=json.loads((folder/'receipts'/'8K'/(k+'.json')).read_text(encoding='utf-8'))
                require(receipt['sources']==[row['sha256']] and receipt['config']['imageConfig']=={'task':'UPSCALE','imageSize':'8K'},'Unmatched upscale')
                require(receipt['file'] in {k+'.jpg',k+'.png',k+'.webp'},'Invalid output name')
                fp=folder/layer/receipt['file']
                expected_hash=receipt['sha256']
            require(not fp.is_symlink() and sha(fp)==expected_hash and expected_hash not in hashes,'Changed or duplicate file')
            with Image.open(fp) as image:
                image.load()
                if layer=='2K':
                    wh=image.size
                    require(wh[0]*4==wh[1]*3 and 2000<=wh[1]<3000,'Expected a 3:4 original at 2K')
                else:
                    require(image.size==tuple(4*n for n in wh) and image.height>=8000,'Unexpected 8K size')
            hashes.add(expected_hash)
            files[layer+'/'+fp.name]=(fp,expected_hash)
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        zpath=Path(temp)/'package.zip'
        with zipfile.ZipFile(zpath,'x',compression=zipfile.ZIP_STORED) as dest:
            for name,(path,_) in sorted(files.items()):
                dest.write(path,name)
        with zipfile.ZipFile(zpath) as source:
            require(set(source.namelist())==set(files),'Unexpected ZIP contents')
            for name,(_,h) in files.items():
                require(hashlib.sha256(source.read(name)).hexdigest()==h,'File changed in transit')
        os.link(zpath,output)
    return len(files)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('selection',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--expected',type=int,required=True)
    p.add_argument('--with-8k',action='store_true')
    a=p.parse_args()
    print(pack(a.folder,a.selection,a.output,a.expected,a.with_8k),'files verified')
