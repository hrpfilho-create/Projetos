import json,html
d=json.load(open("desenhos.json"))
S={"soc":("Social","var(--soc)"),"int":("Íntimo","var(--int)"),"cui":("Cuidado","var(--cui)"),"mol":("Molhado","var(--mol)"),"ser":("Serviço","var(--ser)"),"circ":("Circulação","var(--circ)")}
f=lambda v:f"{v:.1f}".replace(".",",")
rows="".join(f'<tr><td>{html.escape("Vestíbulo da suíte" if n=="Vest." else n)}</td><td><span class="sw" style="background:{S[s][1]}"></span>{S[s][0]}</td><td class="n">{f(a)} m²</td></tr>' for n,s,a in d["tab"])
rows+=f'<tr class="t"><td>Casa (construída pelos eixos)</td><td></td><td class="n">{f(d["tot"])} m²</td></tr>'
ext="".join(f'<tr><td>{html.escape(k)}</td><td class="n">{f(v)}</td></tr>' for k,v in d["ext"].items())
t=open("template.html").read()
for k in ("impl","planta","corte","altA","altB","altC"): t=t.replace("{{"+k+"}}",d[k])
t=t.replace("{{tab}}",rows).replace("{{ext}}",ext)
assert "{{" not in t
open("estudo.html","w").write(t); print(len(t))
