"""Gera o card de estatísticas animado (contador tipo odômetro + barras de linguagens + gráfico).

Uso:  GITHUB_TOKEN=... python tools/gerar_stats.py <usuario> <saida.svg>
Roda sozinho na Action (.github/workflows/cobrinha.yml).
"""
import json
import os
import sys
import urllib.request
from datetime import date
from html import escape as esc

VERMELHO = "#E80000"
FONTE = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace"

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
}"""


def buscar(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "perfil-code-h"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    if "errors" in d:
        raise SystemExit(d["errors"])
    return d["data"]["user"]


def sequencias(dias):
    hoje = date.today().isoformat()
    maior = atual = corrida = 0
    for d in dias:
        if d["contributionCount"] > 0:
            corrida += 1
            maior = max(maior, corrida)
        elif d["date"] != hoje:
            corrida = 0
    # sequência atual: conta de trás pra frente (hoje sem contribuição não quebra)
    for d in reversed(dias):
        if d["contributionCount"] > 0:
            atual += 1
        elif d["date"] == hoje:
            continue
        else:
            break
    return atual, maior


def odometro(valor, x, y, tam, cor, atraso, peso=700):
    """Número que rola como odômetro até o valor final."""
    s = str(valor)
    cw, h = tam * 0.62, tam * 1.25
    partes = [f'<g transform="translate({x} {y})">',
              f'<clipPath id="od{x}_{y}"><rect y="{-tam}" width="{cw * len(s) + 2}" height="{h}"/></clipPath>',
              f'<g clip-path="url(#od{x}_{y})">']
    for i, ch in enumerate(s):
        d = int(ch)
        voltas = 10 + d  # rola uma volta inteira antes de parar
        col = "".join(f'<text x="{i * cw}" y="{k * h}">{k % 10}</text>' for k in range(voltas + 1))
        partes.append(
            f'<g class="rola" style="--fim:{-voltas * h}px;animation-delay:{atraso + i * 0.12:.2f}s" '
            f'font-size="{tam}" font-weight="{peso}" fill="{cor}">{col}</g>')
    partes.append("</g></g>")
    return "".join(partes)


def card(u, login):
    dias = [d for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    atual, maior = sequencias(dias)
    repos = u["repositories"]
    estrelas = sum(n["stargazerCount"] for n in repos["nodes"])
    langs = {}
    for n in repos["nodes"]:
        for e in n["languages"]["edges"]:
            nome = e["node"]["name"]
            langs.setdefault(nome, [0, e["node"]["color"] or "#888"])[0] += e["size"]
    tot = sum(v[0] for v in langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:5]

    metricas = [
        ("contribuições no ano", u["contributionsCollection"]["contributionCalendar"]["totalContributions"]),
        ("commits no ano", u["contributionsCollection"]["totalCommitContributions"]),
        ("sequência atual (dias)", atual),
        ("maior sequência (dias)", maior),
        ("repositórios públicos", repos["totalCount"]),
        ("estrelas recebidas", estrelas),
    ]

    W, H = 900, 400
    blocos = []
    for i, (rot, val) in enumerate(metricas):
        cx, cy = 36 + (i % 2) * 200, 110 + (i // 2) * 72
        blocos.append(f'<g class="surge" style="animation-delay:{0.2 + i * 0.1:.1f}s">'
                      f'<text x="{cx}" y="{cy + 22}" font-size="12" fill="#8A8A8A">{esc(rot)}</text></g>')
        blocos.append(odometro(val, cx, cy, 30, "#FFFFFF" if i % 3 else VERMELHO, 0.3 + i * 0.12))

    # barras de linguagens
    lx, ly = 470, 96
    barras = [f'<text x="{lx}" y="{ly - 18}" font-size="13" fill="#8A8A8A">linguagens (repos públicos)</text>']
    if not top:
        barras.append(f'<text x="{lx}" y="{ly + 20}" font-size="14" fill="#BDBDBD">aparece quando houver repos públicos</text>')
    for i, (nome, (sz, cor)) in enumerate(top):
        pct = sz / tot
        y = ly + i * 34
        barras.append(
            f'<text class="surge" style="animation-delay:{0.4 + i * 0.12:.2f}s" x="{lx}" y="{y + 4}" font-size="14" fill="#FFFFFF">{esc(nome)}</text>'
            f'<text class="surge" style="animation-delay:{0.9 + i * 0.12:.2f}s" x="{lx + 394}" y="{y + 4}" font-size="13" fill="#8A8A8A" text-anchor="end">{pct * 100:.1f}%</text>'
            f'<rect x="{lx}" y="{y + 12}" width="394" height="6" rx="3" fill="#1E1E1E"/>'
            f'<rect class="barra" style="animation-delay:{0.5 + i * 0.12:.2f}s" x="{lx}" y="{y + 12}" width="{max(6, 394 * pct):.1f}" height="6" rx="3" fill="{cor}"/>')

    # gráfico dos últimos 60 dias
    ult = dias[-60:]
    mx = max([d["contributionCount"] for d in ult] + [1])
    gx, gy, gw, gh = 36, 372, 828, 50
    pts = [(gx + i * gw / (len(ult) - 1), gy - d["contributionCount"] / mx * gh) for i, d in enumerate(ult)]
    linha = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"{gx},{gy} {linha} {gx + gw},{gy}"
    ultimo = pts[-1]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  text{{font-family:{FONTE}}}
  .rola{{animation:rola 2.2s cubic-bezier(.15,.9,.25,1) forwards}}
  @keyframes rola{{from{{transform:translateY(0)}}to{{transform:translateY(var(--fim))}}}}
  .surge{{opacity:0;animation:surge .6s ease-out forwards}}
  @keyframes surge{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
  .barra{{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:enche 1.4s cubic-bezier(.2,.9,.3,1) forwards}}
  @keyframes enche{{to{{transform:scaleX(1)}}}}
  .traco{{stroke-dasharray:2000;stroke-dashoffset:2000;animation:traca 2.5s ease-out .6s forwards}}
  @keyframes traca{{to{{stroke-dashoffset:0}}}}
  .area{{opacity:0;animation:surge 1s ease-out 2.2s forwards}}
  .vivo{{animation:vivo 1.6s ease-in-out infinite}}
  @keyframes vivo{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
  @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.surge,.area{{opacity:1}}.barra{{transform:none}}.traco{{stroke-dashoffset:0}}}}
</style>
<defs>
  <linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VERMELHO}" stop-opacity=".35"/><stop offset="1" stop-color="{VERMELHO}" stop-opacity="0"/></linearGradient>
  <linearGradient id="topo" x1="0" x2="1"><stop offset="0" stop-color="{VERMELHO}"/><stop offset="1" stop-color="{VERMELHO}" stop-opacity="0"/></linearGradient>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="#0B0B0B" stroke="#262626" stroke-width="2"/>
<rect x="1" y="1" width="{W - 2}" height="3" rx="1.5" fill="url(#topo)"/>
<text x="36" y="46" font-size="18" font-weight="700" fill="#FFFFFF"><tspan fill="{VERMELHO}">&gt;</tspan> git stats --user {esc(login)}</text>
<circle class="vivo" cx="{W - 120}" cy="40" r="5" fill="{VERMELHO}"/>
<text x="{W - 108}" y="45" font-size="12" fill="#8A8A8A">ao vivo</text>
<line x1="440" y1="80" x2="440" y2="250" stroke="#262626" stroke-width="2"/>
{"".join(blocos)}
{"".join(barras)}
<text x="{gx}" y="{gy - gh - 8}" font-size="11" fill="#6B6B6B">últimos 60 dias</text>
<polygon class="area" points="{area}" fill="url(#ar)"/>
<polyline class="traco" points="{linha}" fill="none" stroke="{VERMELHO}" stroke-width="2" stroke-linejoin="round"/>
<circle class="vivo" cx="{ultimo[0]:.1f}" cy="{ultimo[1]:.1f}" r="4" fill="{VERMELHO}"/>
</svg>
'''


if __name__ == "__main__":
    login, saida = sys.argv[1], sys.argv[2]
    svg = card(buscar(login, os.environ["GITHUB_TOKEN"]), login)
    os.makedirs(os.path.dirname(saida) or ".", exist_ok=True)
    open(saida, "w", encoding="utf8").write(svg)
    print("ok:", saida)
