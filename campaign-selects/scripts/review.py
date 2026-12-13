"""Build a local comparison sheet and technical inventory for one series."""
from pathlib import Path
import argparse,hashlib,json,os,html
from urllib.parse import quote
from PIL import Image,ImageOps

def inventory(folder):
    rows=[]
    for path in sorted(folder.iterdir(),key=lambda p:p.name.casefold()):
        if not path.is_file() or path.suffix.lower() not in (".jpg",".jpeg",".png",".webp",".tif",".tiff"):continue
        with Image.open(path) as src:
            im=ImageOps.exif_transpose(src)
            im.load()
            small=im.convert("L").resize((9,8),Image.Resampling.LANCZOS)
            pixels=small.load()
            h=sum(int(pixels[x,y]>pixels[x+1,y])<<(8*y+x) for y in range(8) for x in range(8))
            rows.append(dict(file=path.name,width=im.width,height=im.height,format=src.format,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),dhash=f"{h:016x}"))
    pairs=[]
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            diff=bin(int(a["dhash"],16)^int(b["dhash"],16)).count("1")
            if diff<=7 or a["sha256"]==b["sha256"]:
                pairs.append(dict(pair=[a["file"],b["file"]],distance=diff,identical=a["sha256"]==b["sha256"]))
    return dict(images=rows,compare=pairs)

def make(folder,out,anchor,expected=None):
    data=inventory(folder)
    rows=data["images"]
    if anchor not in {r["file"] for r in rows}:raise ValueError("Select an anchor inside the image folder")
    data["anchor"]=anchor
    data["expected"]=expected
    data["unique"]=len({r["sha256"] for r in rows})
    data["count_matches"]=len(rows)==data["unique"] and (expected is None or expected==len(rows))
    out.mkdir(parents=True,exist_ok=False)
    (out/"inventory.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    def link(filename):
        return quote(os.path.relpath(folder/filename,out).replace(os.sep,"/"),safe="/.")
    def photo(filename):
        src=link(filename)
        return f'<a href="{src}" target="_blank" rel="noopener"><img src="{src}" alt="{html.escape(filename,quote=True)}"></a>'
    cards=[]
    for r in rows:
        filename=r["file"]
        name=html.escape(filename,quote=True)
        cards.append(f'''<article data-name="{name}" data-hash="{r['sha256']}">{photo(filename)}<h2 dir="auto">{name}</h2>
<small>{r['width']} × {r['height']}</small>
<select aria-label="בחירה עבור {name}"><option value="pending">לבדיקה</option><option value="select">נבחרה</option><option value="retake">תיקון</option><option value="out">בחוץ</option></select><textarea aria-label="הערות עבור {name}" placeholder="פרט לשימור או לתיקון"></textarea></article>''')
    flags=" · ".join(html.escape(" ↔ ".join(p["pair"])) for p in data["compare"])
    page='''<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>בחירת קמפיין</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f3f0eb;color:#24201e;font:16px Arial,sans-serif}main{display:grid;grid-template-columns:minmax(225px,24%) 1fr;gap:22px;padding:20px}aside{align-self:start;position:sticky;top:12px}h1{font-size:24px;margin:4px 0 14px}h2{font-size:16px;overflow-wrap:anywhere}section{display:grid;gap:18px;grid-template-columns:repeat(auto-fill,minmax(min(240px,100%),1fr))}img{width:100%;height:auto;display:block}aside img{max-height:48vh;object-fit:contain;object-position:top}button,select,textarea{border:1px solid #938d87;font:inherit;border-radius:4px;padding:10px;width:100%;margin-top:8px}button{background:#174737;color:white;cursor:pointer}textarea{height:66px}article{padding-bottom:12px;border-bottom:1px solid #aaa}p{line-height:1.4;overflow-wrap:anywhere}small{direction:ltr;display:block}output{display:block;margin-block:8px}summary{cursor:pointer}article[data-v=select]{border-bottom:4px solid #117454}article[data-v=retake]{border-bottom:4px solid #a72924}@media(max-width:650px){main{display:block;padding:10px}aside{position:static;margin-bottom:20px}aside img{max-height:34vh}section{grid-template-columns:repeat(2,1fr);gap:10px}}</style><main><aside><h1>תמונת בסיס</h1>'''+photo(anchor)
    target=str(expected) if expected is not None else "פתוח"
    page+=f'<p>{len(rows)} קבצים · {data["unique"]} ייחודיים · יעד {target}</p>'
    if flags:page+='<details><summary>זוגות להשוואה</summary><p dir="auto">'+flags+'</p></details>'
    page+='''<output aria-live="polite"></output><button>ייצוא הבחירות</button><p>יש לייצא את הבחירות לפני סגירת העמוד.</p></aside><section>'''+''.join(cards)+'''</section></main>
<script>const cards=[...document.querySelectorAll('article')];
const list=()=>cards.map(c=>({file:c.dataset.name,sha256:c.dataset.hash,status:c.querySelector('select').value,note:c.querySelector('textarea').value}));
function update(){cards.forEach(c=>c.dataset.v=c.querySelector('select').value);const rows=list();document.querySelector('output').textContent=rows.filter(r=>r.status==='select').length+' נבחרו · '+rows.filter(r=>r.status==='pending').length+' ממתינות'}
document.addEventListener('change',update);update();
document.querySelector('button').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(list(),null,2)],{type:'application/json'}));a.download='selection.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)};
</script></html>'''
    (out/"review.html").write_text(page,encoding="utf-8")
    return data
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--anchor",required=True)
    p.add_argument("--expected",type=int)
    opts=p.parse_args()
    data=make(opts.folder,opts.out,opts.anchor,opts.expected)
    print(data["unique"],"unique files,",len(data["compare"]),"pairs for review")
    raise SystemExit(0 if data["count_matches"] else 2)
