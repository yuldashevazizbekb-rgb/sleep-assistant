import os
from flask import Flask,request,jsonify,render_template_string
import answer

app = Flask(__name__)
app.json.ensure_ascii = False
arts = answer.load_arts()

page = """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Uyqu yordamchisi</title>
</head>
<body>
<h2>Bola uyqusi boyicha yordamchi</h2>
<p>Savolingizni o'zbek tilida yozing (lotin yoki kirill):</p>
<form method="POST">
<input type="text" name="q" value="{{vopros}}" size="50" placeholder="Savol yozing...">
<button type="submit">Yuborish</button>
</form>
{% if osh %}
<p style="color:red">{{osh}}</p>
{% endif %}
{% if pokaz %}
<hr>
<p><b>Javob:</b> {{otv}}</p>
<p><b>Manba (source):</b> {{src}}</p>
<p><b>Rad etildi (refused):</b> {{ref}}</p>
{% endif %}
</body>
</html>"""

@app.route("/",methods=["GET","POST"])
def index():
    vopros=""
    otv=""
    src=""
    ref=""
    osh=""
    pokaz=False
    if request.method=="POST":
        vopros=request.form.get("q","")
        if vopros==None or vopros.strip()=="":
            osh="Iltimos, savol yozing (bo'sh yuborib bo'lmaydi)."
        elif len(vopros)>1000:
            osh="Savol juda uzun, qisqaroq yozing."
        else:
            try:
                r=answer.otvet(vopros.strip(),arts)
                otv=r["answer"]
                src=r["source"] if r["source"]!=None else "yo'q"
                ref="Ha (True)" if r["refused"] else "Yo'q (False)"
                pokaz=True
            except Exception:
                osh="Xatolik yuz berdi, qayta urinib ko'ring."
    return render_template_string(page,vopros=vopros,otv=otv,src=src,ref=ref,osh=osh,pokaz=pokaz)
@app.route("/ask",methods=["POST"])
def ask():
    d=request.get_json(silent=True)
    if d==None or type(d)!=dict:
        return jsonify({"error":"JSON noto'g'ri yuborildi"}),400
    q=d.get("question")
    if q==None:
        q=d.get("q")
    if type(q)!=str or q.strip()=="":
        return jsonify({"error":"Savol bo'sh bo'lmasligi kerak"}),400
    if len(q)>1000:
        return jsonify({"error":"Savol juda uzun"}),400
    try:
        r=answer.otvet(q.strip(),arts)
        return jsonify({"answer":r["answer"],"source":r["source"],"refused":r["refused"]})
    except Exception:
        return jsonify({"error":"Serverda xatolik"}),500

if __name__=="__main__":
    p=int(os.environ.get("PORT") or 8000)
    app.run(host="0.0.0.0",port=p)
