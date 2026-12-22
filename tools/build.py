"""問題の根拠を原文と照合し、questions.js・manifest.json・sw.js を書き出す"""
import os,sys,json,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+"/src")
from questions import A,Q
src={n:re.sub(r"\s","",open(f"{R}/src/sources/{n}.txt",encoding="utf-8").read()) for n in("保育所保育指針","児童福祉法","設備運営基準")}
out=[];bad=0;ids=set()
for id,a,k,s,o,ans,exp,law,at,q in Q:
    assert a in A and id not in ids; ids.add(id)
    if re.sub(r"\s","",q) not in src[law]: print("NG 原文と不一致",id,q); bad+=1
    if k=="fill":
        if o[ans] not in q: print("NG 答えが根拠にない",id); bad+=1
        body=[re.sub(r"\s","",x) for x in s.split("（　　）")]
        if len(body)!=2: print("NG 空欄",id); bad+=1
    if k!="ox": assert len(set(o))==4,id
    out.append(dict(id=id,a=a,k=k,s=s,o=o,ans=ans,e=exp,src=law+" "+at,q=q))
if bad: sys.exit(1)
ver=re.search(r'APP_VER="([^"]+)"',open(R+"/index.html",encoding="utf-8").read()).group(1) if os.path.exists(R+"/index.html") else "0"
open(R+"/questions.js","w",encoding="utf-8").write("/* tools/build.py が src/questions.py から作る */\nconst AREAS="+json.dumps(A,ensure_ascii=False)+";\nconst QS="+json.dumps(out,ensure_ascii=False)+";\n")
print("OK",len(out),"問",ver,{k:sum(x["a"]==k for x in out) for k in A})
