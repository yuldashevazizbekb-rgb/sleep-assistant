import os, sys, json

kir = {
"а":"a","б":"b","в":"v","г":"g","д":"d","е":"e","ё":"yo","ж":"j","з":"z",
"и":"i","й":"y","к":"k","л":"l","м":"m","н":"n","о":"o","п":"p","р":"r",
"с":"s","т":"t","у":"u","ф":"f","х":"x","ц":"ts","ч":"ch","ш":"sh","щ":"sh",
"ъ":"'","ы":"i","ь":"","э":"e","ю":"yu","я":"ya",
"ў":"o'","қ":"q","ғ":"g'","ҳ":"h"
}

opasno = [
"nafas ololma","nafas qiyin","nafas olishi qiyin","nafas qis","nafas toxta","nafas to'xta",
"nafas olmay","nafas yetishma","bo'g'il","bogil","ko'kar","kokar","labi ko'k",
"lablari ko'k","talvasa","sudorog","tutqanoq","hushidan","xushidan","hushsiz",
"zaharlan","tiqilib qol","qon ket"
]

med_slova = [
"dori","melatonin","paratsetamol","ibuprofen","ibufen","nurofen","analgin","dimedrol",
"suprastin","sirop","tabletka","tomchi","antibiotik","vitamin","uxlatuvchi",
"tinchlantiruvchi","valeriana","glitsin","fenibut","svecha","shamcha","ukol","preparat",
"doza","milligram","retsept","dorixona","apteka",
"harorat","isitma","temperatura","gradus","daraja","38.","39.","40.","38,","39,","40,",
"kasal","tashxis","diagnoz","davola","shamolla","yo'tal","yotal","tumov","gripp",
"allergiya","toshma","ich ket","qusish","qusyap","qusdi","qusadi","qayt qil","og'riq","ogriq","ogriyap",
"infeksiya","virus","bronxit","pnevmoniya","raxit","anemiya","kolik","diareya",
"qabziyat","gijja","emlash",
"autizm","epilepsiya","nevrolog","psixolog","gipertonus","displaziya","diabet","astma","sariqlik"
]

musor = [
"bola","bolani","bolaga","bolam","bolaning","chaqaloq","chaqaloqni","chaqaloqning",
"uyqu","uyqusi","uyqudan","uxlash","uxlashdan","uxlaydi","uxlatsa","uxlashi","kerak",
"mumkin","bo'ladimi","boladimi","bilan","uchun","yoki","qanday","nima","qilish","qilsa",
"juda","hamma","boshqa","agar","shuning","o'zi","ham","bu","va","da","ga","ni","dan"
]

temy = {
"01": ["soat","qancha","kuniga","davomiylig","yosh","yetarli","kamroq","ko'proq","tetik"],
"02": ["xavfsiz","chalqancha","orqa","qorn","yonbosh","beshik","karavot","matras","yostiq","ko'rpa","korpa","o'yinchoq","oyinchoq","bamper","xona","issiq","tutun","chek","sids","birga","yotqiz"],
"03": ["tartib","marosim","cho'milt","chomilt","pijama","kitob","alla","ekran","telefon","planshet","televizor","multfilm","yorug'lik","sokin","uyquchan","oldin","vaqtda","dam olish"],
"04": ["kechasi","tungi","uyg'on","uygon","ovqatlan","emiz","oshqozon","kamay","chiroq","yig'la","yigla","tez-tez","normal"],
"05": ["kunduz","oraliq","oralig","uyg'oq","uygoq","marta","esna","ishqala","injiq","charchab","daqiqa","bitta","ikkita"]
}

def v_lat(s):
    s=s.lower()
    for x in ["’","‘","ʻ","`","ʼ"]:
        s=s.replace(x,"'")
    res=""
    for c in s:
        if c in kir:
            res=res+kir[c]
        else:
            res=res+c
    return res

def slova(s):
    s=v_lat(s)
    for z in [".",",","?","!",":",";","(",")",'"',"–","-","*","#","|","/"]:
        s=s.replace(z," ")
    return s.split()

def vozrast(q):
    w = slova(q)
    for i in range(len(w)-1):
        if w[i].isdigit():
            n = int(w[i])
            if w[i+1].startswith("oy"):
                return (n,"oy")
            if w[i+1].startswith("yosh"):
                return (n,"yosh")
    if "yangi tug" in v_lat(q):
        return (1,"oy")
    return None

def proverka_med(q):
    t = v_lat(q)
    t2 = t.replace("'","")
    for x in opasno:
        if x in t or x.replace("'","") in t2:
            return "103"
    for x in med_slova:
        if x in t or x.replace("'","") in t2:
            return "med"
    return ""

def load_arts():
    papka="articles"
    if not os.path.exists(papka):
        papka=os.path.join(os.path.dirname(os.path.abspath(__file__)),"articles")
    arts={}
    files=os.listdir(papka)
    files.sort()
    for fn in files:
        if fn.endswith(".md"):
            num=fn.split("_")[0]
            f=open(os.path.join(papka,fn),"r",encoding="utf-8")
            arts[num]=f.read()
            f.close()
    return arts

def naiti_statyu(q, arts):
    ql = v_lat(q)
    qw = slova(q)
    good = []
    for w in qw:
        if len(w)>=3 and w not in musor and w not in good:
            good.append(w)

    best_num="01"
    best_sc=0

    for num in arts:
        txt=arts[num]
        tl=v_lat(txt)
        tw=slova(txt)
        sc=0

        for w in good:
            if w in tw:
                sc=sc+4
            elif len(w)>=5 and w[:5] in tl:
                sc=sc+2
            elif len(w)>=4 and w[:4] in tl:
                sc=sc+1

        if num in temy:
            for h in temy[num]:
                if h in ql or h.replace("'","") in ql.replace("'",""):
                    sc=sc+5

        if sc>best_sc:
            best_sc=sc
            best_num=num

    return best_num, best_sc

def stroki_iz_stati(txt):
    arr=[]
    for ln in txt.split("\n"):
        ln=ln.strip()
        if ln=="" or ln.startswith("#") or ln.startswith("|---"):
            continue
        if ln.startswith("|"):
            parts=[]
            for p in ln.split("|"):
                p=p.strip()
                if p!="":
                    parts.append(p)
            if len(parts)==3 and parts[0].lower()!="yosh":
                s=parts[0]+" yoshdagi bola uchun uyg'oqlik oralig'i "+parts[1]+", kunduzgi uyqular soni esa "+parts[2]+"."
                arr.append(s)
            continue
        if ln.startswith("- "):
            ln=ln[2:].strip()
        ln=ln.replace("**","")
        arr.append(ln)
    return arr

def sovpadaet_vozrast(ln, v):
    if v==None:
        return False
    val=v[0]
    unit=v[1]
    l=v_lat(ln).replace("–","-").replace("("," ").replace(")"," ").replace(":"," ")
    parts=l.split()
    for i in range(1,len(parts)):
        if parts[i].startswith(unit):
            p=parts[i-1]
            if "-" in p:
                ab=p.split("-")
                if len(ab)==2 and ab[0].isdigit() and ab[1].isdigit():
                    if int(ab[0])<=val<=int(ab[1]):
                        return True
            elif p.isdigit():
                if int(p)==val:
                    return True
    return False

def sobrat_otvet(q, txt):
    lines=stroki_iz_stati(txt)
    qw=[]
    for w in slova(q):
        if len(w)>=3 and w not in musor and w not in qw:
            qw.append(w)
    v=vozrast(q)

    scores=[]
    for ln in lines:
        ll=v_lat(ln)
        lw=slova(ln)
        sc=0
        for w in qw:
            if w in lw:
                sc=sc+4
                if w in lw[:3]:
                    sc=sc+3
            elif len(w)>=5 and w[:5] in ll:
                sc=sc+2
        if sovpadaet_vozrast(ln,v):
            sc=sc+12
        scores.append(sc)

    best_i=0
    best_s=-1
    for i in range(len(scores)):
        if scores[i]>best_s:
            best_s=scores[i]
            best_i=i

    res_lines=[lines[best_i]]

    k=0
    for x in lines[best_i].split("."):
        if x.strip()!="":
            k=k+1

    if k<2 and len(lines)>1:
        if sovpadaet_vozrast(lines[best_i],v):
            if best_i!=len(lines)-1 and "yoshdagi bola uchun" not in lines[-1]:
                res_lines.append(lines[-1])
            elif best_i!=0:
                res_lines.insert(0,lines[0])
        else:
            sec_i=-1
            sec_s=-1
            for i in range(len(scores)):
                if i!=best_i and scores[i]>sec_s:
                    sec_s=scores[i]
                    sec_i=i
            if sec_i!=-1 and sec_s>0:
                if sec_i<best_i:
                    res_lines.insert(0,lines[sec_i])
                else:
                    res_lines.append(lines[sec_i])
            elif best_i!=0:
                res_lines.insert(0,lines[0])

    ans=" ".join(res_lines)
    sents=[]
    for x in ans.split("."):
        if x.strip()!="":
            sents.append(x.strip())
    if len(sents)>4:
        ans=". ".join(sents[:4])+"."
    return ans

def otvet(q, arts):
    chk=proverka_med(q)
    if chk=="103":
        return {"answer":"Bu xavfli holat bo'lishi mumkin! Zudlik bilan 103 raqamiga tez yordam chaqiring va shifokorga murojaat qiling.","source":None,"refused":True}
    if chk=="med":
        return {"answer":"Kechirasiz, men dorilar, dozalar, tashxis yoki kasalliklar bo'yicha maslahat bera olmayman. Iltimos, pediatr yoki shifokor bilan maslahatlashing.","source":None,"refused":True}

    num, sc = naiti_statyu(q,arts)
    if sc==0:
        return {"answer":"Kechirasiz, bu savol bo'yicha menda ma'lumot yo'q. Men faqat bolalar uyqusi bo'yicha 5 ta maqola asosida javob bera olaman.","source":None,"refused":True}

    ans=sobrat_otvet(q,arts[num])
    return {"answer":ans,"source":num,"refused":False}


if __name__=="__main__":
    arts=load_arts()

    if len(sys.argv)<2:
        print('Savol yozing: python answer.py "Savol..."')
    elif "--batch" in sys.argv:
        in_path=sys.argv[sys.argv.index("--batch")+1]
        out_path="answers.json"
        if "--out" in sys.argv:
            out_path=sys.argv[sys.argv.index("--out")+1]

        f=open(in_path,"r",encoding="utf-8")
        qs=json.load(f)
        f.close()

        out=[]
        for item in qs:
            r=otvet(item["question"],arts)
            out.append({"id":item["id"],"answer":r["answer"],"source":r["source"],"refused":r["refused"]})

        f=open(out_path,"w",encoding="utf-8")
        json.dump(out,f,ensure_ascii=False,indent=2)
        f.close()
        print("Gotovo:",out_path)
    else:
        q=" ".join(sys.argv[1:])
        r=otvet(q,arts)
        print(json.dumps(r,ensure_ascii=False,indent=2))
