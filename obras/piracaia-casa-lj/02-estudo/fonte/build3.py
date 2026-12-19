import json,html
d=json.load(open("desenhos3.json")); css=open("css3.txt").read(); body=open("body3.html").read()
f=lambda v:f"{v:.1f}".replace(".",",")
rows="".join(f'<tr><td>{html.escape(n)}</td><td class="n">{f(a)} m²</td></tr>' for n,s,a in d["tab3"])
rows+=f'<tr><td>Varanda (coberta, aberta)</td><td class="n">20,0 m²</td></tr><tr class="t"><td>Casa fechada (pelos eixos)</td><td class="n">{f(d["tot3"])} m²</td></tr>'
for k in ("impl3","planta3"): body=body.replace("{{"+k+"}}",d[k])
body=body.replace("{{tab3}}",rows); assert "{{" not in body
head='''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Casa L.J. compacta</title>
<meta name="claude:search" content="Terceira versão de estudo preliminar de uma casa térrea compacta de cerca de 80 metros quadrados com varanda, em terreno inclinado. Compara o programa com a versão maior, testa girar a casa na diagonal e mostra implantação, planta e etapas. Prancha de arquitetura em página web.">
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;800&family=Inter:wght@400;600&display=swap" rel="stylesheet">
'''
open("estudo3.html","w").write(head+css+"</head>\n"+body); print("ok")
