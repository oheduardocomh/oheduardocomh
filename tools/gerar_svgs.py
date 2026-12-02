"""Gera os SVGs animados do perfil (banner, terminal e divisor).

Uso:  python tools/gerar_svgs.py      (rodar na raiz do repo)
Edite FRASES e LINHAS_TERMINAL abaixo para trocar os textos.
"""
import re
from html import escape as esc
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
VERMELHO = "#E80000"
FONTE = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace"

# ---------------------------------------------------------------- textos
TITULO = "Web · Mobile · Dados"
FRASES = [
    "transformando ideias em código",
    "sistemas web e apps mobile",
    "automação que poupa tempo",
    "sempre construindo algo novo",
]
LINHAS_TERMINAL = [  # (comando, resposta)
    ("whoami", "Heduardo  ·  Code H>"),
    ("cat foco.txt", "Web · Mobile (Android & iOS) · Dados & automação"),
    ("cat stack.txt", "JS/Node · Python · .NET · MySQL · Docker"),
    ("echo $STATUS", "sempre construindo algo novo"),
]


# ---------------------------------------------------------------- helpers
def paths(nome):
    s = (ASSETS / nome).read_text(encoding="utf8")
    return re.findall(r"<path[^>]*/>", s, re.S)


def timeline(f, total, dt=0.05):
    """Amostra f(t) e devolve (values, keyTimes) só nos pontos de mudança (calcMode discrete)."""
    vals, keys, ult = [], [], None
    n = int(total / dt)
    for i in range(n):
        v = round(f(i * dt), 1)
        if v != ult:
            vals.append(v)
            keys.append(round(i / n, 4))
            ult = v
    return ";".join(map(str, vals)), ";".join(map(str, keys))


def anim(attr, f, total):
    v, k = timeline(f, total)
    return (f'<animate attributeName="{attr}" values="{v}" keyTimes="{k}" '
            f'dur="{total}s" calcMode="discrete" repeatCount="indefinite"/>')


# ---------------------------------------------------------------- banner
# ordem dos paths no logo: 0-1 seta ">", 2-7 partes vermelhas do H, 8-9 e, 10-11 d, 12-13 C, 14-15 o
GRUPOS = [("C", (12, 13), "letra", 0.10), ("o", (14, 15), "letra", 0.22),
          ("d", (10, 11), "letra", 0.34), ("e", (8, 9), "letra", 0.46),
          ("h1", (6, 7), "h", 0.70), ("h2", (2, 3), "h", 0.82), ("h3", (4, 5), "h", 0.94),
          ("seta", (0, 1), "seta", 1.20)]


def banner(arquivo_logo, bg, fg, muted, grade, saida, glow=0.22, brilho=0.6):
    ps = paths(arquivo_logo)
    logo = []
    for _, idx, cls, atraso in GRUPOS:
        corpo = "".join(ps[i] for i in idx)
        logo.append(f'<g class="{cls}" style="animation-delay:{atraso}s,{atraso + 1.2}s">{corpo}</g>')
    logo = "\n".join(logo)

    # frase digitando / apagando em loop
    cw = 13.2  # largura de um caractere monoespaçado a 22px
    janelas, t = [], 2.2
    for fr in FRASES:
        dig, segura, apaga = len(fr) * 0.06, 2.2, len(fr) * 0.025
        janelas.append((t, t + dig, t + dig + segura, t + dig + segura + apaga, len(fr)))
        t += dig + segura + apaga + 0.35
    total = round(t, 2)

    def largura(j):
        a, b, c, d, n = janelas[j]
        def f(t):
            if t < a or t >= d: return 0
            if t < b: return int((t - a) / 0.06 + 1) * cw
            if t < c: return n * cw
            return max(0, n - int((t - c) / 0.025 + 1)) * cw
        return f

    def cursor_x(t):
        for j in range(len(janelas)):
            w = largura(j)(t)
            if w: return 787 + w
        return 787

    clips, textos = [], []
    for j, fr in enumerate(FRASES):
        clips.append(f'<clipPath id="cf{j}"><rect x="787" y="218" height="32" width="0">'
                     f'{anim("width", largura(j), total)}</rect></clipPath>')
        textos.append(f'<text x="787" y="240" clip-path="url(#cf{j})">{esc(fr)}</text>')

    particulas = []
    simbolos = ["{ }", "</>", "01", "=>", ";", "( )", "#", "[ ]", "&&", "H>"]
    for i in range(14):
        x = 40 + (i * 89) % 1200
        y = 300 + (i * 37) % 60
        d = 7 + (i * 1.7) % 6
        cor = VERMELHO if i % 3 == 0 else muted
        particulas.append(f'<text class="pt" x="{x}" y="{y}" fill="{cor}" '
                          f'style="animation-duration:{d:.1f}s;animation-delay:{-(i * 1.3) % d:.1f}s">'
                          f'{esc(simbolos[i % len(simbolos)])}</text>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="360" viewBox="0 0 1280 360">
<style>
  .letra,.h,.seta{{transform-box:fill-box;transform-origin:center;opacity:0}}
  .letra{{animation:cai .7s cubic-bezier(.2,1.6,.4,1) forwards}}
  .h{{animation:pula .8s cubic-bezier(.2,1.8,.4,1) forwards}}
  .seta{{animation:entra .7s cubic-bezier(.2,1.5,.4,1) forwards,cutuca 2.6s ease-in-out infinite}}
  @keyframes cai{{from{{opacity:0;transform:translateY(-40px) rotate(-8deg)}}to{{opacity:1;transform:none}}}}
  @keyframes pula{{from{{opacity:0;transform:scale(0)}}to{{opacity:1;transform:none}}}}
  @keyframes entra{{from{{opacity:0;transform:translateX(-50px)}}to{{opacity:1;transform:none}}}}
  @keyframes cutuca{{0%,60%,100%{{opacity:1;transform:none}}75%{{opacity:1;transform:translateX(10px)}}}}
  .brilho{{opacity:0;animation:brilha 3s ease-in-out 1.8s infinite}}
  @keyframes brilha{{0%,100%{{opacity:{brilho/4}}}50%{{opacity:{brilho}}}}}
  .info{{opacity:0;animation:surge .8s ease-out forwards}}
  @keyframes surge{{from{{opacity:0;transform:translateX(30px)}}to{{opacity:1;transform:none}}}}
  .linha{{stroke-dasharray:140;stroke-dashoffset:140;animation:risca 1s ease-out 1.3s forwards}}
  @keyframes risca{{to{{stroke-dashoffset:0}}}}
  .scan{{animation:varre 6s linear infinite}}
  @keyframes varre{{from{{transform:translateY(-80px)}}to{{transform:translateY(400px)}}}}
  .pt{{font:16px {FONTE};opacity:0;animation-name:sobe;animation-timing-function:linear;animation-iteration-count:infinite}}
  @keyframes sobe{{0%{{opacity:0;transform:translateY(0)}}15%{{opacity:.3}}80%{{opacity:.15}}100%{{opacity:0;transform:translateY(-300px)}}}}
  .pisca{{animation:pisca 1s steps(1) infinite}}
  @keyframes pisca{{50%{{opacity:0}}}}
  @media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}.pt,.scan{{display:none}}}}
</style>
<defs>
  <clipPath id="moldura"><rect width="1280" height="360" rx="20"/></clipPath>
  <pattern id="grade" width="32" height="32" patternUnits="userSpaceOnUse">
    <path d="M32 0H0V32" fill="none" stroke="{grade}" stroke-width="1"/>
  </pattern>
  <radialGradient id="glow" cx="0.3" cy="0.5" r="0.55">
    <stop offset="0" stop-color="{VERMELHO}" stop-opacity="{glow}"/>
    <stop offset="1" stop-color="{VERMELHO}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="faixa" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{VERMELHO}" stop-opacity="0"/>
    <stop offset="0.5" stop-color="{VERMELHO}" stop-opacity="0.07"/>
    <stop offset="1" stop-color="{VERMELHO}" stop-opacity="0"/>
  </linearGradient>
  <filter id="blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14"/></filter>
  {"".join(clips)}
</defs>
<g clip-path="url(#moldura)">
  <rect width="1280" height="360" fill="{bg}"/>
  <rect width="1280" height="360" fill="url(#grade)"/>
  <rect width="1280" height="360" fill="url(#glow)"/>
  <rect class="scan" width="1280" height="80" fill="url(#faixa)"/>
  {"".join(particulas)}
  <rect width="8" height="360" fill="{VERMELHO}"/>
</g>
<g transform="translate(90 92) scale(1.35) translate(-55 -165)">
  <g class="brilho" filter="url(#blur)">{"".join(ps[i] for i in range(2, 8))}</g>
  {logo}
</g>
<line class="linha" x1="720" y1="110" x2="720" y2="250" stroke="{muted}" stroke-opacity="0.4" stroke-width="2"/>
<g font-family="{FONTE}">
  <text class="info" style="animation-delay:1.4s" x="760" y="150" font-size="22" fill="{VERMELHO}">~/heduardo</text>
  <text class="info" style="animation-delay:1.6s" x="760" y="196" font-size="34" font-weight="700" fill="{fg}">{esc(TITULO)}</text>
  <g class="info" style="animation-delay:1.9s" font-size="22" fill="{muted}">
    <text x="760" y="240" fill="{VERMELHO}">&gt;</text>
    {"".join(textos)}
    <rect class="pisca" y="222" width="12" height="22" fill="{VERMELHO}" x="787">{anim("x", cursor_x, total)}</rect>
  </g>
</g>
</svg>
'''
    (ASSETS / saida).write_text(svg, encoding="utf8")


# ---------------------------------------------------------------- terminal
def terminal():
    W, cw, lh, x0, y0 = 900, 9.6, 30, 32, 96  # 16px mono
    eventos, t = [], 0.8
    for cmd, resp in LINHAS_TERMINAL:
        eventos.append(("cmd", cmd, t, t + len(cmd) * 0.07))
        t += len(cmd) * 0.07 + 0.35
        eventos.append(("resp", resp, t, t + 0.01))
        t += 0.9
    fim = t + 3.5
    total = round(fim + 0.6, 2)
    H = y0 + lh * len(eventos) + 40

    linhas, clips, cursor_pos = [], [], []
    for i, (tipo, txt, a, b) in enumerate(eventos):
        y = y0 + i * lh
        pref = "$ " if tipo == "cmd" else "→ "
        n = len(pref + txt)
        largura_tot = n * cw
        if tipo == "cmd":
            def f(t, a=a, b=b, txt=txt):
                if t < a or t >= fim: return 0
                k = min(len(txt), int((t - a) / 0.07 + 1))
                return (2 + k) * cw
        else:
            def f(t, a=a, lt=largura_tot):
                return lt if a <= t < fim else 0
        clips.append(f'<clipPath id="tl{i}"><rect x="{x0}" y="{y - 20}" height="28" width="0">'
                     f'{anim("width", f, total)}</rect></clipPath>')
        cor_pref = VERMELHO if tipo == "cmd" else "#6B6B6B"
        cor_txt = "#FFFFFF" if tipo == "cmd" else "#BDBDBD"
        linhas.append(f'<text x="{x0}" y="{y}" clip-path="url(#tl{i})"><tspan fill="{cor_pref}">{pref}</tspan>'
                      f'<tspan fill="{cor_txt}">{esc(txt)}</tspan></text>')
        cursor_pos.append((tipo, a, b, y, len(txt)))

    def cx(t):
        x, ultima = x0 + 2 * cw, None
        for i, (tipo, a, b, y, n) in enumerate(cursor_pos):
            if tipo == "cmd" and t >= a:
                ultima = (a, y, n)
        if ultima is None or t >= fim:
            return x0 + 2 * cw
        a, y, n = ultima
        k = min(n, int((t - a) / 0.07 + 1))
        # depois da última resposta, o cursor vai para um prompt novo
        if t >= cursor_pos[-1][1]:
            return x0 + 2 * cw
        return x0 + (2 + k) * cw

    def cy(t):
        y = y0 - 16
        for tipo, a, b, yy, n in cursor_pos:
            if tipo == "cmd" and t >= a: y = yy - 16
        if t >= cursor_pos[-1][1] and t < fim: y = y0 + len(eventos) * lh - 16
        if t >= fim: y = y0 - 16
        return y

    def prompt_final(t):
        return 1 if cursor_pos[-1][1] <= t < fim else 0

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
  .pisca{{animation:pisca 1s steps(1) infinite}}
  @keyframes pisca{{50%{{opacity:0}}}}
</style>
<defs>{"".join(clips)}
  <linearGradient id="topo" x1="0" x2="1"><stop offset="0" stop-color="{VERMELHO}"/><stop offset="1" stop-color="{VERMELHO}" stop-opacity="0"/></linearGradient>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="#0B0B0B" stroke="#262626" stroke-width="2"/>
<rect x="1" y="1" width="{W - 2}" height="44" rx="14" fill="#141414"/>
<rect x="1" y="30" width="{W - 2}" height="15" fill="#141414"/>
<rect x="1" y="44" width="{W - 2}" height="2" fill="url(#topo)"/>
<circle cx="28" cy="23" r="7" fill="{VERMELHO}"/><circle cx="52" cy="23" r="7" fill="#3A3A3A"/><circle cx="76" cy="23" r="7" fill="#3A3A3A"/>
<text x="{W / 2}" y="28" text-anchor="middle" font-family="{FONTE}" font-size="13" fill="#8A8A8A">oheduardocomh@code-h: ~</text>
<g font-family="{FONTE}" font-size="16" xml:space="preserve">
{"".join(linhas)}
<text x="{x0}" y="{y0 + len(eventos) * lh}" fill="{VERMELHO}" opacity="0">$ {anim("opacity", prompt_final, total)}</text>
</g>
<rect class="pisca" width="9" height="20" fill="{VERMELHO}" x="{x0 + 2 * cw}" y="{y0 - 16}">{anim("x", cx, total)}{anim("y", cy, total)}</rect>
</svg>
'''
    (ASSETS / "terminal.svg").write_text(svg, encoding="utf8")


# ---------------------------------------------------------------- divisor
def divisor():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="24" viewBox="0 0 1280 24">
<defs>
  <linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{VERMELHO}" stop-opacity="0"/><stop offset=".5" stop-color="{VERMELHO}"/><stop offset="1" stop-color="{VERMELHO}" stop-opacity="0"/></linearGradient>
</defs>
<rect x="0" y="11" width="1280" height="2" fill="#808080" fill-opacity=".25"/>
<rect y="10" width="240" height="4" rx="2" fill="url(#g)">
  <animate attributeName="x" values="-240;1280" dur="3.5s" repeatCount="indefinite"/>
</rect>
<circle cy="12" r="4" fill="{VERMELHO}"><animate attributeName="cx" values="-120;1400" dur="3.5s" repeatCount="indefinite"/></circle>
</svg>
'''
    (ASSETS / "divisor.svg").write_text(svg, encoding="utf8")


if __name__ == "__main__":
    banner("logo-dark.svg", "#0B0B0B", "#FFFFFF", "#A3A3A3", "#181818", "banner-dark.svg")
    banner("logo-light.svg", "#FFFFFF", "#0B0B0B", "#525252", "#F0F0F0", "banner-light.svg", glow=0.07, brilho=0.3)
    terminal()
    divisor()
    print("SVGs gerados em", ASSETS)
