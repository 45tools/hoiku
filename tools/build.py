"""問題を根拠と照合し、questions.js・manifest.json・sw.js を書き出す
  python3 tools/build.py            全部照合して書き出す
  python3 tools/build.py --draft    合わない問題を一覧にするだけ（書き出さない）
出典が法令・指針：src/sources/ の原文に根拠の文があるか
出典が「定説」：src/refs/（公開しない照合用の参考ページ）に語があるか。src/refs が無い環境では飛ばして知らせる
出典が「計算」：コードの構成音・移調・音程を計算する"""
import os,sys,json,re,glob,unicodedata
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+"/src")
from questions import A as OLD_A,Q as OLD_Q
DRAFT="--draft" in sys.argv
SUBJ=[("psy","保育の心理学",100),("gen","保育原理",100),("fam","子ども家庭福祉",100),("wel","社会福祉",100),("edu","教育原理",50),("care","社会的養護",50),("hea","子どもの保健",100),("food","子どもの食と栄養",100),("prac","保育実習理論",100)]
THEME={"mind":"心と育ち","sick":"病気・けが・安全","food":"ごはんと栄養","play":"遊び・歌・絵本","law":"制度とお金"}
OLD_THEME={"kihon":"mind","yogo":"mind","keikaku":"play","naiyo":"play","shien":"mind","hou":"law"}
ALIAS={"設備運営基準":"児童福祉施設の設備及び運営に関する基準"}
NG=[]
def ng(i,m): NG.append(f"{i}: {m}")
nz=lambda s:re.sub(r"\s","",unicodedata.normalize("NFKC",s)).replace(",","、").replace("。.","。")
_c={}
def text(d,n):
    if (d,n) not in _c:
        p=f"{R}/src/{d}/{n}.txt";_c[d,n]=nz(open(p,encoding="utf-8").read()) if os.path.exists(p) else None
    return _c[d,n]
N="ド ド♯ レ ミ♭ ミ ファ ファ♯ ソ ラ♭ ラ シ♭ シ".split();L="C C# D Eb E F F# G Ab A Bb B".split()
def calc(q):
    k,v=q.split(":")
    if k=="chord":
        c,t=v.split("=");m=re.match(r"([A-G][#b]?)(m?7?)$",c);r=L.index(m[1]);iv={"":[0,4,7],"m":[0,3,7],"7":[0,4,7,10]}[m[2]];return "・".join(N[(r+i)%12] for i in iv)==t
    if k=="transpose": m=re.match(r"(\w+)\+(\d+)=(\w+)",v);return L[(L.index(m[1])+int(m[2]))%12]==m[3]
    if k=="interval": m=re.match(r"(.+)-(.+)=(\d+)",v);return (N.index(m[2])-N.index(m[1]))%12==int(m[3])
AREAS=[];QS=[]
def add(id,su,a,k,s,o,ans,e,law,at,q,tip=""):
    if any(x["id"]==id for x in QS): ng(id,"番号が重複")
    show=""
    if law=="定説":
        pages=[t for t in(text("refs",p) for p in at.split(";")) if t]
        if not os.path.isdir(R+"/src/refs"): pass
        elif not pages: ng(id,"参考ページなし "+at)
        else:
            for w in q.split(";"):
                if not any(nz(v) in t for v in w.split("/") for t in pages): ng(id,f"参考ページに語がない「{w}」 {at}")
        src="一般に認められている学説・事項"
    elif law=="計算":
        if not calc(q): ng(id,"計算が合わない "+q)
        src="音楽の基礎（計算で確認）"
    else:
        t=text("sources",ALIAS.get(law,law)) or text("sources",law);b=nz(q)
        if t is None: ng(id,"原文ファイルなし "+law)
        elif b not in t:
            n=len(b)
            while n>5 and b[:n] not in t:n-=1
            i=t.find(b[:n]);ng(id,f"原文と不一致 {law}：…{b[max(0,n-8):n]}｜{b[n:n+25]} ← 原文 {t[i+n-8:i+n+45] if n>5 else '見つからない'}")
        src=law+" "+at;show=q
        if k=="fill" and nz(re.sub(r"[（(].*?[）)]$","",o[ans])) not in b: ng(id,"答えが根拠の文にない")
    if k=="fill" and len(s.split("（　　）"))!=2: ng(id,"空欄が1つでない")
    if k=="ox":
        if len(o)!=3: ng(id,"○×の文が3つでない")
        if not all(x[2] for x in o if not x[1]): ng(id,"×の理由がない")
    elif len(set(o))!=4: ng(id,"選択肢が4つでない")
    if len(e)>130: ng(id,f"解説が長い {len(e)}")
    if tip and len(tip)>75: ng(id,f"ひとことが長い {len(tip)}")
    QS.append(dict(id=id,su=su,a=a,k=k,s=s,o=o,ans=ans,e=e,src=src,q=show,**({"tip":tip} if tip else {})))
from questions import TIPS
for k,v in OLD_A.items(): AREAS.append(dict(k=k,n=v,su="gen",th=OLD_THEME[k]))
for id,a,k,s,o,ans,e,law,at,q in OLD_Q: add(id,"gen",a,k,s,[list(x) for x in o] if k=="ox" else o,ans,e,law,at,q,TIPS.get(id,""))
for su,_,_ in SUBJ:
    p=f"{R}/src/q/{su}.txt"
    for ln in open(p,encoding="utf-8"):
        ln=ln.rstrip("\n")
        if not ln: continue
        if ln[0]=="@": k,n,th=ln[1:].split("|");assert th in THEME,ln;a=f"{su}-{k}";AREAS.append(dict(k=a,n=n,su=su,th=th));continue
        f=ln.split("|")
        if len(f) not in(8,9): ng(ln[:12],f"列の数 {len(f)}");continue
        id,k,s,o,e,law,at,q=f[:8];o=[x.strip() for x in o.split(" / ")]
        if k=="ox":
            oo=[]
            for x in o:
                v,t=x.split(":",1);t,_,w=t.partition(">");oo.append([t.strip(),int(v),w.strip()])
            add(f"{su}-{id}",su,a,k,s,oo,None,e,law,at,q,*f[8:])
        else: add(f"{su}-{id}",su,a,k,s,o,0,e,law,at,q,*f[8:])
print(len(QS),"問",{n:sum(x["su"]==k for x in QS) for k,n,_ in SUBJ},"ひとこと",sum("tip" in x for x in QS))
if NG: print(f"NG {len(NG)}件\n"+"\n".join(NG))
if NG or DRAFT: sys.exit(1 if NG else 0)
html=open(R+"/index.html",encoding="utf-8").read();ver=re.search(r'APP_VER="([^"]+)"',html)[1]
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(",",":"))
open(R+"/questions.js","w",encoding="utf-8").write("/* tools/build.py が src/ から作る */\nconst SUBJ="+J([dict(k=k,n=n,p=p) for k,n,p in SUBJ])+";\nconst THEME="+J(THEME)+";\nconst AREAS="+J(AREAS)+";\nconst QS="+J(QS)+";\n")
open(R+"/manifest.json","w",encoding="utf-8").write(json.dumps(dict(name="45 Hoiku 保育士試験の勉強",short_name="45 Hoiku",start_url="./",scope="./",display="standalone",background_color="#F3F7F4",theme_color="#F3F7F4",icons=[dict(src="icon-192.png",sizes="192x192",type="image/png"),dict(src="icon-512.png",sizes="512x512",type="image/png",purpose="any maskable")]),ensure_ascii=False,indent=1))
open(R+"/sw.js","w",encoding="utf-8").write('const C="hoiku-'+ver+'";\nconst FILES=["./","index.html","questions.js","manifest.json","icon-180.png","icon-192.png","icon-512.png"];\n'+r'''self.addEventListener("install",e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES.map(u=>new Request(u,{cache:"reload"})))).catch(()=>{}));self.skipWaiting()});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(x=>x.startsWith("hoiku-")&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{const r=e.request;if(r.method!=="GET"||!r.url.startsWith(self.location.origin))return;const key=r.url.split("#")[0].split("?")[0];
  e.respondWith(fetch(r,{cache:"no-cache"}).then(s=>{if(s.ok){const p=s.clone();caches.open(C).then(c=>c.put(key,p))}return s}).catch(()=>caches.match(key).then(m=>m||(r.mode==="navigate"?caches.match(new URL("index.html",self.registration.scope).href):undefined))))});
''')
print("OK 書き出し",ver)
