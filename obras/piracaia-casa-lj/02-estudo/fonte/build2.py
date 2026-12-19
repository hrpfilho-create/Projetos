# Monta estudo2.html a partir de desenhos2.json (gerado por desenhos2.py), css.txt e body2.html
import json,html
d=json.load(open("desenhos2.json")); css=open("css.txt").read(); body=open("body2.html").read()
f=lambda v:f"{v:.1f}".replace(".",",")
rows="".join(f'<tr><td>{html.escape("Vestíbulo da suíte" if n=="Vest." else n)}</td><td class="n">{f(a)} m²</td></tr>' for n,s,a in d["tab2"])
rows+=f'<tr class="t"><td>Casa (pelos eixos)</td><td class="n">{f(d["tot2"])} m²</td></tr>'
for k in ("impl2","planta2","giros"): body=body.replace("{{"+k+"}}",d[k])
body=body.replace("{{tab2}}",rows); assert "{{" not in body
head=open("head2.html").read()
open("estudo2.html","w").write(head+css+"</head>\n"+body)
