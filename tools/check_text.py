"""条番号の確認と、選択肢の偏りの点検"""
import re,os,sys,unicodedata,collections
import types
P=os.path.dirname(os.path.abspath(__file__))+"/build.py";sys.argv=[P,"--draft"];b=types.ModuleType("b");b.__file__=P
try: exec(compile(open(P,encoding="utf-8").read(),P,"exec"),b.__dict__)
except SystemExit: pass
R=b.R;K="〇一二三四五六七八九"
def num(k):
    if k.isdigit(): return int(k)
    n=0;c=0
    for x in k:
        if x in K:c=K.index(x)
        elif x=="十":n+=(c or 1)*10;c=0
        elif x=="百":n+=(c or 1)*100;c=0
    return n+c
def art(s):
    m=re.match(r"第([\d一二三四五六七八九十百]+)条((?:の[\d一二三四五六七八九十]+)*)",s)
    return m and (num(m[1]),)+tuple(num(x) for x in re.findall(r"の([^の]+)",m[2]))
bad=0
for q in b.QS:
    if not q["q"]: continue
    law,_,at=q["src"].partition(" ");law=b.ALIAS.get(law,law);want=[art(x) for x in at.split("・")]
    if not want[0]: continue
    t=open(f"{R}/src/sources/{law}.txt",encoding="utf-8").read();heads=[(m.start(),art(m[1])) for m in re.finditer(r"(?:^|\n)\s*(?:（[^\n]*）\s*)?(第[\d一二三四五六七八九十百]+条(?:の[\d一二三四五六七八九十]+)*)(?=[ 　\n]|$|[^ぁ-ん―、])",t)]
    # 空白を消した位置と対応
    flat="";pos=[]
    for i,c in enumerate(t):
        for d in unicodedata.normalize("NFKC",c):
            if not d.isspace(): flat+=("、" if d=="," else d);pos.append(i)
    z=b.nz(q["q"]);ps=[pos[m.start()] for m in re.finditer(re.escape(z),flat)]   # 同じ文が何か所かにあれば、どれかが合えばよい
    got=[([a for s,a in heads if s<=p] or [None])[-1] for p in ps]
    if got and not set(got)&set(want): print("条番号？",q["id"],at,"→ 実際",got[0],q["q"][:24]);bad+=1
print("条番号の食い違い",bad)
lng=[q["id"] for q in b.QS if q["k"] in("one","case","fill") and len(q["o"][q["ans"]])>1.6*max(len(x) for i,x in enumerate(q["o"]) if i!=q["ans"]) and len(q["o"][q["ans"]])>12]
one=[q for q in b.QS if q["k"] in("one","case")]
print("正解がいちばん長い",sum(len(q["o"][q["ans"]])==max(map(len,q["o"])) and [len(x) for x in q["o"]].count(max(map(len,q["o"])))==1 for q in one),"/",len(one),"  極端",lng)
print("○×の並び",collections.Counter("".join(sorted(str(x[1]) for x in q["o"])) for q in b.QS if q["k"]=="ox"))
