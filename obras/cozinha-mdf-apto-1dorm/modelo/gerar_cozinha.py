"""Modelo paramétrico da cozinha linear em MDF (apto 1 dorm, planta de vendas).

Gera, a partir das premissas abaixo:
  - ../02-quantitativos/plano_de_corte.csv   (lista de peças por módulo)
  - ../02-quantitativos/ferragens.csv        (ferragens e acessórios)
  - ../02-quantitativos/resumo.csv           (área por chapa, nº de chapas, fita de borda)
  - modulos.json                             (geometria usada pela página 3D)

Unidades: metros. Eixo x ao longo da parede (0 = face do shaft, ao lado do tanque),
y = profundidade a partir da parede, z = altura a partir do piso acabado.

TODAS as medidas são ESTIMADAS a partir da planta humanizada de vendas (escala
inferida pelas cotas 3,57 / 5,51 / 2,45). Refazer com medição em loco antes de produzir.
"""
import csv, json, math, pathlib

AQUI = pathlib.Path(__file__).parent
QT = AQUI.parent / "02-quantitativos"

# ---------------- premissas (Estimado / A confirmar) ----------------
L_PAREDE = 3.80      # comprimento livre da parede da cozinha (shaft -> fim da parede)
PE_DIREITO = 2.50    # A confirmar (forro de gesso na cozinha?)
RODAPE = 0.10        # rodapé recuado (PVC/alumínio) sobre pés reguláveis
H_INF = 0.77         # altura da caixa inferior
TAMPO = 0.03         # granito 2 cm + engrossamento -> bancada acabada a 0,90
P_INF = 0.55         # profundidade da caixa inferior (tampo 0,60)
Z_AER = 1.55         # base dos aéreos (0,65 acima da bancada)
H_AER = 0.70         # altura dos aéreos -> topo a 2,25
P_AER = 0.33         # profundidade da caixa aérea (0,35 com porta)
E_CX, E_FR, E_FD = 0.015, 0.018, 0.006   # espessuras: caixa, frentes, fundo
FOLGA = 0.003        # folga entre frentes
CHAPA = (2.75, 1.84) # chapa padrão de MDF (m)
PERDA = 0.20         # perda de plano de corte (Estimado)

# ---------------- módulos ----------------
# tipo: caixa | nicho ; frentes: lista de (tipo, altura) de baixo p/ cima
INFERIORES = [
    dict(id="M1", nome="Armário sob tanque", w=0.50, mat="MDF RU", fundo=False,
         frentes=[("porta", None)], prat=0, obs="Tanque de embutir inox ~40x40 no tampo. Sem fundo (acesso ao sifão/registro)."),
    dict(id="M2", nome="Nicho lava e seca (frontal)", w=0.62, tipo="nicho",
         obs="Vão livre 0,62 x 0,87 (sem rodapé). Só máquina de abertura frontal com até 0,85 de altura."),
    dict(id="M3", nome="Gaveteiro 3 gavetas", w=0.38, mat="MDF BP", fundo=True,
         frentes=[("gaveta", 0.32), ("gaveta", 0.25), ("gaveta", 0.20)], prat=0, obs="Talheres / panos / utensílios."),
    dict(id="M4", nome="Armário sob cooktop", w=0.60, mat="MDF BP", fundo=True,
         frentes=[("porta2", 0.65), ("falsa", 0.12)], prat=1, obs="Frente falsa fixa: espaço técnico do cooktop (gás/elétrica)."),
    dict(id="M5", nome="Armário sob pia", w=0.80, mat="MDF RU", fundo=False,
         frentes=[("porta2", None)], prat=0, obs="Cuba inox ~50x40. Sem fundo e sem prateleira; base com proteção (manta alumínio)."),
    dict(id="M6", nome="Porta-temperos/tábuas", w=0.15, mat="MDF BP", fundo=True,
         frentes=[("porta", None)], prat=2, obs="Absorve a diferença da medição em loco."),
]
GELADEIRA = dict(id="G", nome="Vão geladeira", w=0.75, h=1.90,
                 obs="Vão 0,75 x 1,90 (geladeira até ~0,70 x 1,85 + ventilação). Lateral de acabamento 18 mm até 2,25.")
AEREOS = [
    dict(id="A1", nome="Aéreo lavanderia", w=0.50, frentes=[("porta", None)], prat=1),
    dict(id="A2", nome="Aéreo c/ nicho micro-ondas", w=0.62, frentes=[("nicho", 0.40), ("basc", 0.30)], prat=0,
         obs="Nicho aberto 0,62 x 0,40. Conferir profundidade do micro (caixa 0,33)."),
    dict(id="A3", nome="Aéreo 1 porta", w=0.38, frentes=[("porta", None)], prat=1),
    dict(id="A4", nome="Aéreo c/ depurador", w=0.60, frentes=[("depurador", 0.20), ("basc", 0.50)], prat=0,
         obs="Depurador slim 60 cm embutido; base a 0,65 do cooktop (gás) ou conforme manual."),
    dict(id="A5", nome="Aéreo 2 portas", w=0.95, frentes=[("porta2", None)], prat=1),
    dict(id="A6", nome="Aéreo sobre geladeira", w=0.75, z=1.90, h=0.35, frentes=[("basc", None)], prat=0),
]

assert abs(sum(m["w"] for m in INFERIORES) + GELADEIRA["w"] - L_PAREDE) < 1e-6, "inferiores != parede"
assert abs(sum(m["w"] for m in AEREOS) - L_PAREDE) < 1e-6, "aéreos != parede"

pecas, ferr, geo = [], {}, []

def peca(mod, nome, a, b, esp, mat, qtd=1, fita=0.0):
    pecas.append(dict(modulo=mod, peca=nome, comp_mm=round(max(a, b)*1000), larg_mm=round(min(a, b)*1000),
                      esp_mm=round(esp*1000), material=mat, qtd=qtd, fita_m=round(fita*qtd, 2)))

def fer(item, q):
    ferr[item] = ferr.get(item, 0) + q

def frentes(mod, w, h, lista, mat_fr="MDF BP cor"):
    """Divide a altura em frentes; None = ocupa o restante. Retorna geometria das frentes."""
    fixas = sum(fh for _, fh in lista if fh)
    livres = [f for f in lista if not f[1]]
    resto = (h - fixas) / max(1, len(livres))
    z, out = 0.0, []
    for tipo, fh in lista:
        fh = fh or resto
        if tipo in ("porta", "porta2", "gaveta", "falsa", "basc"):
            n = 2 if tipo == "porta2" else 1
            fw, fhh = w / n - FOLGA, fh - FOLGA
            peca(mod, {"porta": "Porta", "porta2": "Porta", "gaveta": "Frente gaveta",
                       "falsa": "Frente falsa", "basc": "Porta basculante"}[tipo],
                 fhh, fw, E_FR, mat_fr, n, fita=2*(fw+fhh))
            if tipo in ("porta", "porta2"):
                fer("Dobradiça 35 mm c/ amortecedor", 2*n if fhh <= 0.9 else 3*n)
            if tipo == "basc":
                fer("Dobradiça 35 mm c/ amortecedor", 2); fer("Pistão a gás 80N (basculante)", 1)
            if tipo != "falsa":
                fer("Puxador perfil alumínio (m)", round(fw, 2) if tipo in ("gaveta", "basc") else 0.15*n)
            if tipo == "gaveta":
                fer("Corrediça telescópica 450 mm (par)", 1)
                ci = fh - 0.06
                peca(mod, "Gaveta lateral", P_INF-0.10, ci, E_CX, "MDF BP branco", 2, fita=P_INF-0.10)
                peca(mod, "Gaveta frente/fundo", w-2*E_CX-0.026-2*E_CX, ci, E_CX, "MDF BP branco", 2, fita=w-0.08)
                peca(mod, "Gaveta fundo", P_INF-0.10, w-2*E_CX-0.026, E_FD, "MDF BP branco", 1)
        out.append(dict(tipo=tipo, z=round(z, 3), h=round(fh, 3), n=2 if tipo == "porta2" else 1))
        z += fh
    return out

def caixa(mod, w, h, d, mat, fundo=True, prat=0, aereo=False):
    cor = "MDF RU branco" if mat == "MDF RU" else "MDF BP branco"
    wi = w - 2*E_CX
    peca(mod, "Lateral", h, d, E_CX, cor, 2, fita=h)
    peca(mod, "Base", wi, d, E_CX, cor, 1, fita=wi)
    if aereo:
        peca(mod, "Tampo da caixa", wi, d, E_CX, cor, 1, fita=wi)
        fer("Suporte p/ armário aéreo (par)", 1)
    else:
        peca(mod, "Travessa superior", wi, 0.10, E_CX, cor, 2, fita=wi)
        fer("Pé regulável plástico", 4)
    if fundo:
        peca(mod, "Fundo", w-0.01, h-0.01, E_FD, "MDF BP branco", 1)
    if prat:
        peca(mod, "Prateleira", wi-0.002, d-0.03, E_CX, cor, prat, fita=wi)
        fer("Suporte de prateleira (pino)", 4*prat)

x = 0.0
for m in INFERIORES:
    g = dict(id=m["id"], nome=m["nome"], x=round(x, 3), w=m["w"], grupo="inferior", obs=m.get("obs", ""))
    if m.get("tipo") == "nicho":
        g.update(z=0, h=RODAPE+H_INF, d=P_INF, nicho=True, frentes=[])
    else:
        caixa(m["id"], m["w"], H_INF, P_INF, m["mat"], m["fundo"], m["prat"])
        g.update(z=RODAPE, h=H_INF, d=P_INF, mat=m["mat"],
                 frentes=frentes(m["id"], m["w"], H_INF, m["frentes"]))
    geo.append(g); x += m["w"]

xg = x
peca("G", "Lateral de acabamento", 2.25, 0.60, E_FR, "MDF BP cor", 1, fita=2.25+0.60)
geo.append(dict(id="G", nome=GELADEIRA["nome"], x=round(xg, 3), w=GELADEIRA["w"], z=0, h=GELADEIRA["h"],
                d=0.60, grupo="geladeira", obs=GELADEIRA["obs"], frentes=[]))

# rodapé e tampo (não-MDF)
L_rod = sum(m["w"] for m in INFERIORES if m.get("tipo") != "nicho")
fer("Rodapé PVC/alumínio h=10 cm (m)", round(L_rod, 2))
fer("Clip de rodapé", math.ceil(L_rod/0.5)*2)

x = 0.0
for m in AEREOS:
    z, h = m.get("z", Z_AER), m.get("h", H_AER)
    caixa(m["id"], m["w"], h, P_AER, "MDF BP", True, m["prat"], aereo=True)
    geo.append(dict(id=m["id"], nome=m["nome"], x=round(x, 3), w=m["w"], z=z, h=h, d=P_AER, grupo="aereo",
                    obs=m.get("obs", ""), frentes=frentes(m["id"], m["w"], h, m["frentes"])))
    x += m["w"]

# ---------------- saídas ----------------
QT.mkdir(exist_ok=True)
with open(QT/"plano_de_corte.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, fieldnames=list(pecas[0].keys()), delimiter=";")
    wr.writeheader(); wr.writerows(pecas)
with open(QT/"ferragens.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f, delimiter=";"); wr.writerow(["item", "qtd"])
    for k, v in ferr.items(): wr.writerow([k, round(v, 2)])

resumo = {}
for p in pecas:
    k = f'{p["material"]} {p["esp_mm"]} mm'
    r = resumo.setdefault(k, dict(area=0.0, fita=0.0))
    r["area"] += p["comp_mm"]*p["larg_mm"]*p["qtd"]/1e6
    r["fita"] += p["fita_m"]
ach = CHAPA[0]*CHAPA[1]
linhas = []
for k, r in resumo.items():
    n = math.ceil(r["area"]*(1+PERDA)/ach)
    linhas.append(dict(material=k, area_liquida_m2=round(r["area"], 2), area_c_perda_m2=round(r["area"]*(1+PERDA), 2),
                       chapas_275x184=n, fita_borda_m=round(r["fita"]*1.10, 1)))
with open(QT/"resumo.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), delimiter=";")
    wr.writeheader(); wr.writerows(linhas)

premissas = dict(L_PAREDE=L_PAREDE, PE_DIREITO=PE_DIREITO, RODAPE=RODAPE, H_INF=H_INF, TAMPO=TAMPO,
                 P_INF=P_INF, Z_AER=Z_AER, H_AER=H_AER, P_AER=P_AER, PERDA=PERDA)
json.dump(dict(premissas=premissas, modulos=geo, pecas=pecas, ferragens=ferr, resumo=linhas),
          open(AQUI/"modulos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

for l in linhas: print(l)
print(len(pecas), "linhas de peças;", sum(p["qtd"] for p in pecas), "peças")

# página 3D: injeta os dados no modelo HTML
tpl = (AQUI/"cozinha_template.html").read_text(encoding="utf-8")
dados = json.dumps(dict(premissas=premissas, modulos=geo, pecas=pecas, ferragens=ferr, resumo=linhas), ensure_ascii=False)
(AQUI/"cozinha.html").write_text(tpl.replace("__DATA__", dados), encoding="utf-8")
print("cozinha.html gerado")
