"""Group yt-dlp variants and read luminance statistics locally. Requires Pillow."""
import argparse,json,re,statistics
from pathlib import Path
from PIL import Image,ImageOps

def read_set(folder):
    groups={}
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() not in {".jpeg",".jpg",".webp",".png",".avif"} or not path.is_file(): continue
        key=re.sub(r"\.\d+$","",path.stem)
        try:
            with Image.open(path) as img:
                w,h=img.size
                img.verify()
        except (OSError,ValueError,SyntaxError) as exc:
            raise ValueError("Unreadable variant "+path.name) from exc
        groups.setdefault(key,[]).append((w*h,path.stat().st_size,path))
    rows=[]
    with_meta=any((folder/(key+".info.json")).is_file() for key in groups)
    for key,items in sorted(groups.items()):
        path=max(items,key=lambda r:r[:2])[2]
        info=folder/(key+".info.json")
        if with_meta and not info.is_file(): continue
        meta=json.loads(info.read_text(encoding="utf-8")) if info.is_file() else {}
        with Image.open(path) as src:
            im=ImageOps.exif_transpose(src).convert("RGB")
            w,h=im.size
            im.thumbnail((480,640))
            sw,sh=im.size
            side=max(1,min(sw,sh)//14)
            px=im.load()
            def y(x,j):
                r,g,b=px[x,j]
                return .2126*r+.7152*g+.0722*b
            l=sorted(y(i,j) for j in range(sh) for i in range(sw))
            corners=[y(i,j) for j in range(side) for left in (0,sw-side) for i in range(left,left+side)]
            rows.append(dict(item=key,selected=path.name,variants=len(items),width=w,height=h,
                             playlist_index=meta.get("playlist_index"),possible_video=any(f.get("vcodec") not in (None,"none") or f.get("ext") in ("mp4","webm","mov") for f in (meta.get("formats") or [])),
                             luma_05_50_95=[round(l[round((len(l)-1)*q)]) for q in (.05,.50,.95)],
                             upper_corners=round(statistics.median(corners))))
    if not rows:raise ValueError("No readable image files in this folder")
    return rows

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    rows=read_set(args.folder)
    with args.output.open("x",encoding="utf-8") as f: json.dump(rows,f,indent=2,ensure_ascii=False)
    print(len(rows),"reference items")
