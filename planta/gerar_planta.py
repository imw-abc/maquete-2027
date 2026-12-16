"""Gera a planta baixa simplificada (apresentação) da IMW ABC 2027.

Uso interno: as medidas abaixo estão em metros e servem só para desenhar
tudo em escala dentro do terreno de 20 x 50 m. Nenhuma medida aparece
no desenho final (regra da apresentação para a liderança).

Saída: planta/opcao-a.svg e planta/opcao-b.svg
"""

from pathlib import Path

S = 20  # pixels por metro (escala do desenho)
LOT_W, LOT_D = 20, 50
W, H = 1800, 1370
FONT = "Inter, 'DejaVu Sans', Arial, sans-serif"

C = {
    "lote": "#f4efe4",
    "borda": "#7d725e",
    "grama": "#cfe3bf",
    "grama2": "#b9d6a6",
    "piso": "#e8e2d5",
    "asfalto": "#d5d8dc",
    "templo": "#f8e6c3",
    "altar": "#e0b25a",
    "banco": "#a7834a",
    "salas": "#cfe0f3",
    "wc": "#d3ecef",
    "hall": "#f3f1ea",
    "escada": "#e4ded1",
    "elevador": "#cdc5de",
    "cozinha": "#f3c3a0",
    "lanches": "#fbe2b2",
    "mesa": "#d9a85b",
    "rampa": "#9fcfdc",
    "pcd": "#3b78c2",
    "parede": "#4a4337",
    "texto": "#3a342b",
}


class Svg:
    def __init__(self):
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def render(self):
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" font-family="{FONT}">\n'
            + "\n".join(self.parts)
            + "\n</svg>\n"
        )


def fmt(v):
    v = round(v, 1)
    return (f"{v:.0f}" if v == int(v) else f"{v:.1f}").replace(".", ",")


class Lot:
    """Desenha em coordenadas de metros: x = largura (0-20), y = do fundo (0) até a rua (50)."""

    def __init__(self, svg, ox, oy, fade_front=False):
        self.svg, self.ox, self.oy = svg, ox, oy
        self.fade_front = fade_front

    def X(self, x):
        return self.ox + x * S

    def Y(self, y):
        return self.oy + y * S

    def rect(self, x, y, w, h, fill, stroke="none", sw=1, rx=0, extra=""):
        self.svg.add(
            f'<rect x="{self.X(x):.1f}" y="{self.Y(y):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" '
            f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
        )

    def line(self, x1, y1, x2, y2, stroke, sw=1, extra=""):
        self.svg.add(
            f'<line x1="{self.X(x1):.1f}" y1="{self.Y(y1):.1f}" x2="{self.X(x2):.1f}" y2="{self.Y(y2):.1f}" '
            f'stroke="{stroke}" stroke-width="{sw}" {extra}/>'
        )

    def circle(self, x, y, r, fill, stroke="none", sw=1):
        self.svg.add(
            f'<circle cx="{self.X(x):.1f}" cy="{self.Y(y):.1f}" r="{r*S:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )

    def text(self, x, y, s, size=12, weight=500, fill=C["texto"], anchor="middle", rotate=0, extra=""):
        tx, ty = self.X(x), self.Y(y)
        rot = f' transform="rotate({rotate} {tx:.1f} {ty:.1f})"' if rotate else ""
        self.svg.add(
            f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" dominant-baseline="middle"{rot} {extra}>{s}</text>'
        )

    def sug(self, x, y, s, size=9.5, anchor="middle", rotate=0):
        """Medida sugerida (itálico, cinza)."""
        self.text(x, y, s, size, 600, fill="#6f6a8f", anchor=anchor, rotate=rotate,
                  extra='font-style="italic"')

    def room(self, x, y, w, h, fill, label=None, size=12, sw=2.5, dim=False):
        self.rect(x, y, w, h, fill, C["parede"], sw)
        if dim:
            self.sug(x + w / 2, y + h / 2 + 0.75, f"{fmt(w)} x {fmt(h)} m")
            label = label or ""
            y -= 0.45
        if label:
            lines = label.split("|")
            n = len(lines)
            for i, ln in enumerate(lines):
                self.text(x + w / 2, y + h / 2 + (i - (n - 1) / 2) * (size * 1.2 / S), ln, size, 600)

    def door(self, x, y, w, horizontal=True):
        # abertura na parede (traço claro) + arco de porta
        if horizontal:
            self.line(x, y, x + w, y, "#ffffff", 5)
        else:
            self.line(x, y, x, y + w, "#ffffff", 5)

    # ------------------------------------------------------------- elementos
    def stairs(self, x, y, w, h, label="Escada"):
        self.rect(x, y, w, h, C["escada"], C["parede"], 2.5)
        steps = int(h / 0.3)
        for i in range(1, steps):
            yy = y + i * h / steps
            self.line(x + 0.15, yy, x + w / 2 - 0.1, yy, "#9a8f7a", 1)
            self.line(x + w / 2 + 0.1, yy, x + w - 0.15, yy, "#9a8f7a", 1)
        self.line(x + w / 2, y + 0.2, x + w / 2, y + h - 0.2, "#9a8f7a", 1.5)
        self.text(x + w / 2, y + h / 2, label, 10, 700, extra='paint-order="stroke" stroke="#e4ded1" stroke-width="4"')

    def elevator(self, x, y, w, h):
        self.rect(x, y, w, h, C["elevador"], C["parede"], 2.5)
        self.line(x + 0.3, y + 0.3, x + w - 0.3, y + h - 0.3, "#8f86a8", 1.2)
        self.line(x + w - 0.3, y + 0.3, x + 0.3, y + h - 0.3, "#8f86a8", 1.2)
        self.text(x + w / 2, y + h / 2, "Elevador", 9, 700, rotate=-90, extra='paint-order="stroke" stroke="#cdc5de" stroke-width="4"')

    def car(self, cx, cy, horizontal=True, color="#ffffff"):
        if horizontal:
            w, h = 4.2, 1.8
        else:
            w, h = 1.8, 4.2
        self.rect(cx - w / 2, cy - h / 2, w, h, color, "#8a8f96", 1.2, rx=7)
        if horizontal:
            self.rect(cx - 0.9, cy - h / 2 + 0.25, 1.9, h - 0.5, "#b9c4d0", rx=4)
        else:
            self.rect(cx - w / 2 + 0.25, cy - 0.9, w - 0.5, 1.9, "#b9c4d0", rx=4)

    def tree(self, x, y, r=1.0):
        self.circle(x, y, r, "#8fbf7a", "#6d9e5a", 1.5)
        self.circle(x - r * 0.25, y - r * 0.25, r * 0.45, "#a6cf90")

    def bench_block(self, x0, x1, y0, y1, step=0.9):
        y = y0
        while y + 0.45 <= y1:
            self.rect(x0, y, x1 - x0, 0.45, C["banco"], rx=2)
            y += step

    def table(self, x, y):
        self.circle(x, y, 0.55, C["mesa"], "#b98a40", 1)
        for dx, dy in ((0.85, 0), (-0.85, 0), (0, 0.85), (0, -0.85)):
            self.circle(x + dx, y + dy, 0.22, "#ffffff", "#b98a40", 1)

    def arrow(self, x1, y1, x2, y2, color="#2f6f84", sw=2.2):
        self.line(x1, y1, x2, y2, color, sw, 'marker-end="url(#seta)"')

    def pcd_symbol(self, x, y, size=16, color="#ffffff"):
        self.text(x, y, "♿", size, 700, fill=color, extra='font-family="DejaVu Sans"')


def defs(svg):
    svg.add(
        """<defs>
  <marker id="seta" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
    <path d="M0,0 L10,5 L0,10 z" fill="#2f6f84"/>
  </marker>
  <pattern id="grama" width="14" height="14" patternUnits="userSpaceOnUse">
    <rect width="14" height="14" fill="#cfe3bf"/>
    <circle cx="3" cy="4" r="1.1" fill="#b4d39f"/><circle cx="10" cy="10" r="1.1" fill="#b4d39f"/>
  </pattern>
  <pattern id="piso" width="16" height="16" patternUnits="userSpaceOnUse">
    <rect width="16" height="16" fill="#e8e2d5"/>
    <path d="M0 0 H16 M0 0 V16" stroke="#dcd4c3" stroke-width="1"/>
  </pattern>
  <pattern id="pcdfaixa" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="8" height="8" fill="#d5d8dc"/><rect width="4" height="8" fill="#ffffff"/>
  </pattern>
  <filter id="sombra" x="-5%" y="-5%" width="110%" height="110%">
    <feDropShadow dx="0" dy="3" stdDeviation="5" flood-color="#000" flood-opacity="0.18"/>
  </filter>
</defs>"""
    )


# ------------------------------------------------------------------ áreas
def lot_base(L, title, subtitle):
    svg = L.svg
    # título do painel
    svg.add(
        f'<text x="{L.X(10):.0f}" y="{L.oy-92}" font-size="22" font-weight="800" fill="{C["texto"]}" text-anchor="middle">{title}</text>'
    )
    svg.add(
        f'<text x="{L.X(10):.0f}" y="{L.oy-68}" font-size="14" font-weight="500" fill="#7a705e" text-anchor="middle">{subtitle}</text>'
    )
    L.text(10, -0.55, "FUNDOS", 12, 700, fill="#8a7f6a", extra='letter-spacing="3"')
    # terreno
    svg.add(
        f'<rect x="{L.X(0)}" y="{L.Y(0)}" width="{LOT_W*S}" height="{LOT_D*S}" fill="url(#grama)" stroke="{C["borda"]}" stroke-width="3" filter="url(#sombra)"/>'
    )
    # rua
    svg.add(
        f'<rect x="{L.X(-2)}" y="{L.Y(50.3)}" width="{24*S}" height="{2.2*S}" rx="6" fill="#5d6168"/>'
    )
    for xm in (-1.2, 2.8, 15.2, 19.2):
        L.rect(xm, 51.3, 2, 0.15, "#f2d36b")
    dimensions(L)
    L.text(10, 51.4, "RUA", 13, 800, fill="#ffffff", extra='letter-spacing="4" paint-order="stroke" stroke="#5d6168" stroke-width="6"')


def dimensions(L):
    """Cotas do terreno: única medida mostrada na apresentação (pedido do usuário)."""
    col = "#7d725e"
    # largura (abaixo da rua)
    yb = 53.6
    L.line(0, yb, 20, yb, col, 1.5)
    for x in (0, 20):
        L.line(x, yb - 0.5, x, yb + 0.5, col, 1.5)
        L.line(x, 50, x, yb + 0.5, col, 0.8, 'stroke-dasharray="3 3"')
    L.text(10, yb, "20 m", 14, 800, fill=col, extra='paint-order="stroke" stroke="#fbf9f4" stroke-width="10"')
    # comprimento (lado esquerdo)
    xl = -1.6
    L.line(xl, 0, xl, 50, col, 1.5)
    for y in (0, 50):
        L.line(xl - 0.5, y, xl + 0.5, y, col, 1.5)
    L.text(xl, 25, "50 m", 14, 800, fill=col, rotate=-90, extra='paint-order="stroke" stroke="#fbf9f4" stroke-width="10"')
    # medidas sugeridas: prédio e área da frente (lado direito) e largura do prédio (topo)
    sc = "#6f6a8f"
    xr = 21.4
    L.line(xr, 0, xr, 50, sc, 1.2)
    for y in (0, 15, 50):
        L.line(xr - 0.4, y, xr + 0.4, y, sc, 1.2)
    L.svg.add(f'<rect x="{L.X(xr)-7:.0f}" y="{L.Y(5.9):.0f}" width="14" height="{1.6*S*2:.0f}" fill="#fbf9f4"/>')
    L.svg.add(f'<rect x="{L.X(xr)-7:.0f}" y="{L.Y(30.9):.0f}" width="14" height="{1.6*S*2:.0f}" fill="#fbf9f4"/>')
    L.sug(xr, 7.5, "15 m", 12, rotate=-90)
    L.sug(xr, 32.5, "35 m", 12, rotate=-90)
    yt = -1.6
    L.line(1, yt, 19, yt, sc, 1.2)
    for x in (1, 19):
        L.line(x, yt - 0.4, x, yt + 0.4, sc, 1.2)
    L.svg.add(f'<rect x="{L.X(10)-60:.0f}" y="{L.Y(yt)-9:.0f}" width="120" height="18" fill="#fbf9f4"/>')
    L.sug(10, yt, "18 m (prédio)", 11)


def corridors(L):
    # corredores laterais ao longo do templo
    L.rect(0, 0, 1, 15, "url(#piso)")
    L.rect(19, 0, 1, 15, "url(#piso)")
    L.text(0.5, 7.5, "corredor · 1 m", 9, 600, fill="#8a7f6a", rotate=-90)
    L.text(19.5, 7.5, "corredor · 1 m", 9, 600, fill="#8a7f6a", rotate=-90)


def parking(L, y0, y0r, accessible_first=True):
    """Estacionamento. Fileira esquerda começa em y0; a direita em y0r (abaixo da cozinha/lanches)."""
    y1 = 50
    # calçada de pedestres acessível (lado esquerdo), do portão até o prédio
    L.rect(0, y0, 2, y1 - y0, "url(#piso)")
    L.text(1, (y0 + y1) / 2 + 3, "Calçada de pedestres · 2 m", 10, 700, fill="#7a705e", rotate=-90)
    # asfalto: pista + fileira esquerda; fileira direita só depois da cozinha/lanches
    L.rect(2, y0, 11, y1 - y0, C["asfalto"])
    L.rect(13, y0r, 5, y1 - y0r, C["asfalto"])
    # jardim lateral direito
    L.rect(18, y0r, 2, y1 - y0r, "url(#grama)")
    for yy in range(int(y0r) + 2, 50, 5):
        L.tree(19, yy + 0.5, 0.85)
    mid = 10
    yy = y0 + 1.6
    while yy < y1 - 1:
        L.line(mid, yy, mid, min(yy + 1.2, y1 - 0.5), "#ffffff", 2)
        yy += 2.4
    L.arrow(mid - 2.3, y1 - 0.4, mid - 2.3, y1 - 4.5)
    L.arrow(mid + 2.3, y1 - 4.5, mid + 2.3, y1 - 0.4)
    L.text(mid, y1 - 3.0, "Entrada", 11, 800, fill="#5d6168")
    L.text(mid, y1 - 2.2, "de veículos", 11, 800, fill="#5d6168")

    def row(x0, x1, left_side, ystart):
        y = ystart + 0.5
        k = 0
        while y + 2.5 <= y1 - 1.5:
            special = None
            if left_side and accessible_first:
                special = {0: "pcd", 1: "faixa", 2: "idoso"}.get(k)
            if special == "faixa":
                L.rect(x0, y, x1 - x0, 1.2, "url(#pcdfaixa)")
                y += 1.2
                k += 1
                continue
            L.rect(x0, y, x1 - x0, 2.5, "none", "#ffffff", 2)
            if special == "pcd":
                L.rect(x0 + 0.1, y + 0.1, x1 - x0 - 0.2, 2.3, C["pcd"], rx=3)
                L.pcd_symbol((x0 + x1) / 2, y + 1.25, 20)
            elif special == "idoso":
                L.rect(x0 + 0.1, y + 0.1, x1 - x0 - 0.2, 2.3, "#e9a23b", rx=3)
                L.text((x0 + x1) / 2, y + 1.25, "IDOSO", 11, 800, fill="#ffffff")
            elif (k * 7 + int(x0)) % 3 != 0:
                L.car((x0 + x1) / 2, y + 1.25, True, ["#ffffff", "#f1f3f5", "#e7ecf2"][k % 3])
            y += 2.5
            k += 1

    row(2, 7, True, y0)
    row(13, 18, False, y0r)
    L.sug(4.5, y1 - 0.8, "vagas 2,5 x 5 m", 8.5)
    L.sug(15.5, y1 - 0.8, "vagas 2,5 x 5 m", 8.5)
    L.sug(10, y0 + 0.9, "pista 6 m", 9)
    L.text(10, (y0 + y1) / 2 - 2, "ESTACIONAMENTO", 12, 800, fill="#6b7078", rotate=-90,
           extra='letter-spacing="3" paint-order="stroke" stroke="#d5d8dc" stroke-width="10"')


def cantina(L, y):
    """Espaço para lanches (7 x 7 m) e cozinha (7 x 5 m) encostados na lateral direita,
    fora do caminho de pedestres que vem da calçada esquerda até o templo."""
    kx, lw = 13, 7
    L.rect(kx, y, lw, 12, "url(#piso)")
    L.rect(kx, y, lw, 7, C["lanches"], "#c9a45f", 2, extra='stroke-dasharray="6 4"')
    for tx in (kx + 1.9, kx + 5.1):
        for ty in (y + 1.5, y + 3.9):
            L.table(tx, ty)
    L.text(kx + lw / 2, y + 5.55, "Espaço para lanches", 10.5, 800, fill="#8a6522",
           extra='paint-order="stroke" stroke="#fbe2b2" stroke-width="5"')
    L.sug(kx + lw / 2, y + 6.3, "7 x 7 m (coberto)", 9)
    L.room(kx, y + 7, lw, 5, C["cozinha"], "Cozinha", 13, dim=True)
    L.rect(kx + 1, y + 6.85, lw - 2, 0.3, "#8a5a33", rx=2)  # balcão de atendimento


def templo_hall(L, x0, x1, ytop, nave_label=True):
    """Templo ocupando o prédio entre ytop (altar ao fundo) e a faixa da frente."""
    # salão
    L.room(1, 0, 18, 11, C["templo"], None)
    # altar / púlpito
    L.rect(5, 0.6, 10, 2.6, C["altar"], "#a97f2e", 1.5, rx=10)
    L.rect(9.3, 2.3, 1.4, 0.7, "#8a5a1e", rx=3)
    L.text(10, 1.5, "Altar", 13, 800, fill="#5b3e10")
    # salas de apoio atrás/lado do altar
    L.room(1, 0, 3.5, 3.6, "#efe0c0", "Sala|pastoral", 9.5, 2)
    L.room(15.5, 0, 3.5, 3.6, "#efe0c0", "Som e|mídia", 9.5, 2)
    # bancos (corredor central e laterais livres)
    L.bench_block(2.6, 8.8, 4.4, 10.6)
    L.bench_block(11.2, 17.4, 4.4, 10.6)
    if nave_label:
        L.text(10, 7.5, "TEMPLO", 13, 900, fill="#b08a43", rotate=-90, extra='letter-spacing="3"')
    # espaço para cadeira de rodas (NBR 9050) na última fileira
    L.rect(2.6, 10.0, 1.0, 0.9, C["pcd"], rx=2)
    L.rect(16.4, 10.0, 1.0, 0.9, C["pcd"], rx=2)


def salas_floor(L, label_offset=1, side_hall=False):
    n = label_offset
    # fileira do fundo: 4 salas
    xs = [1, 5.5, 10, 14.5, 19]
    for i in range(4):
        L.room(xs[i], 0, xs[i + 1] - xs[i], 5, C["salas"], f"Sala {n}", 12, dim=True)
        n += 1
    # corredor
    L.rect(1, 5, 18, 2, C["hall"], C["parede"], 0)
    L.text(10, 6, "Corredor", 10, 600, fill="#8a7f6a")
    # segunda fileira
    if side_hall:
        # hall de entrada sobe pela esquerda até o corredor
        L.room(7, 7, 6, 3, C["salas"], f"Sala {n}", 12, dim=True)
        L.room(13, 7, 6, 3, C["salas"], f"Sala {n+1}", 12, dim=True)
        L.rect(7, 10, 12, 1, C["hall"])
        L.door(9.5, 7, 1)
        L.door(15.5, 7, 1)
    else:
        L.room(1, 7, 7, 4, C["salas"], f"Sala {n}", 12, dim=True)
        L.rect(8, 7, 2.5, 4, C["hall"])
        L.room(10.5, 7, 8.5, 4, C["salas"], f"Sala {n+1}", 12, dim=True)
        L.door(5.5, 7, 1)
        L.door(11.5, 7, 1)
    # portas das salas
    for i in range(4):
        L.door(xs[i] + 1, 5, 1)
    # contorno externo
    L.rect(1, 0, 18, 15, "none", C["parede"], 4)


def front_band(L, layout):
    """Faixa da frente do prédio (y 11-15): escada, elevador, hall, banheiros."""
    for kind, x0, x1, extra in layout:
        w = x1 - x0
        if kind == "escada":
            L.stairs(x0, 11, w, 4)
        elif kind == "elevador":
            L.elevator(x0, 11.6, w, 2.8)
            L.rect(x0, 11, w, 0.6, C["hall"], C["parede"], 0)
            L.rect(x0, 14.4, w, 0.6, C["hall"], C["parede"], 0)
        elif kind == "wc":
            bw = w / 3
            L.room(x0, 11, bw, 4, C["wc"], "WC|masc.", 9.5)
            L.room(x0 + bw, 11, bw, 4, C["wc"], "WC|fem.", 9.5)
            L.room(x0 + 2 * bw, 11, bw, 4, C["wc"], "", 9.5)
            L.pcd_symbol(x0 + 2.5 * bw, 12.6, 16, C["pcd"])
            L.text(x0 + 2.5 * bw, 13.8, "WC", 9.5, 600)
        elif kind == "hall":
            L.room(x0, 11, w, 4, C["hall"], extra or "Hall", 11)
    L.rect(1, 0, 18, 15, "none", C["parede"], 4)


def entrance_marker(L, x, y, label, up=True):
    L.door(x - 1.2, 15, 2.4)
    L.arrow(x, y + 2.2, x, y + 0.3) if up else None
    L.text(x, y + 2.9, label, 10, 800, fill="#2f6f84")


def ramp(L, top_level=False):
    """Rampa em zigue-zague (NBR 9050: inclinação suave, lances curtos e patamares).

    4 lances ao longo da largura, patamares nas pontas. Ocupa x 6.4-19, y 15-23.
    Sobe de baixo (perto dos lanches) até a porta do andar de cima, na frente do prédio, à direita.
    """
    xl0, xl1 = 6.4, 7.9   # patamares da esquerda
    xr0, xr1 = 17.5, 19.0  # patamares da direita
    lanes = [(21.3, "rl"), (19.3, "lr"), (17.3, "rl"), (15.3, "lr")]  # (y, sentido), de baixo para cima
    alpha = "" if not top_level else ""
    # base
    L.rect(6.4, 15, 12.6, 8, "#e8f3f6", "#6aa7b9", 1.5, rx=4)
    for y, d in lanes:
        L.rect(xl1, y, xr0 - xl1, 1.5, C["rampa"], "#4f93a8", 1.2)
        # guarda-corpo/corrimão
        L.line(xl1, y - 0.15, xr0, y - 0.15, "#4f93a8", 1.5)
        L.line(xl1, y + 1.65, xr0, y + 1.65, "#4f93a8", 1.5)
        if d == "rl":
            L.arrow(xr0 - 0.6, y + 0.75, xl1 + 0.6, y + 0.75)
        else:
            L.arrow(xl1 + 0.6, y + 0.75, xr0 - 0.6, y + 0.75)
    # patamares
    L.rect(xr0, 21.0, 1.5, 2.0, "#cfe6ee", "#4f93a8", 1.2)   # início
    L.rect(xl0, 19.1, 1.5, 3.9, "#cfe6ee", "#4f93a8", 1.2)
    L.rect(xr0, 17.1, 1.5, 3.9, "#cfe6ee", "#4f93a8", 1.2)
    L.rect(xl0, 15.1, 1.5, 3.9, "#cfe6ee", "#4f93a8", 1.2)
    L.rect(xr0, 15.0, 1.5, 2.0, "#bfe0ea", "#2f6f84", 2)      # chegada
    L.text(12.7, 15, "", 1)
    L.text(18.25, 22.2, "início", 8.5, 800, fill="#2f6f84")
    L.text(18.25, 16.0, "chegada", 8, 800, fill="#2f6f84")
    L.text(12.7, 23.6, "RAMPA DE ACESSO AO TEMPLO", 10.5, 800, fill="#2f6f84", extra='letter-spacing="1"')
    if top_level:
        L.sug(12.7, 24.5, "inclinação 8,33% (1:12) · 4 lances de ~9,6 m · largura 1,5 m", 9)
        L.sug(12.7, 25.3, "patamares de descanso entre os lances · sobe ~3 m", 9)


# ------------------------------------------------------------------ painéis
def option_a(svg):
    # ---------- térreo
    L = Lot(svg, 110, 240)
    lot_base(L, "Térreo", "Templo, lanches, cozinha e estacionamento")
    corridors(L)
    # praça de entrada
    L.rect(0, 15, 20, 3, "url(#piso)")
    L.text(15.5, 16.3, "Praça de entrada", 11, 700, fill="#7a705e")
    L.sug(15.5, 17.1, "faixa de 3 m", 9)
    cantina(L, 18)
    parking(L, 18, 30.5)
    # caminho livre: calçada à esquerda -> praça -> porta do hall
    L.arrow(1.7, 44, 1.7, 17.4)
    L.arrow(2.2, 17.0, 9.6, 17.0)
    L.arrow(10, 17.0, 10, 15.4)
    L.text(5.5, 16.0, "caminho livre até o templo", 9.5, 700, fill="#2f6f84")
    # prédio
    templo_hall(L, 1, 19, 0)
    front_band(L, [("escada", 1, 4.5, None), ("elevador", 4.5, 6.5, None),
                   ("hall", 6.5, 13, "Hall de|entrada"), ("wc", 13, 19, None)])
    L.door(8.5, 11, 3)
    L.door(8.5, 15, 3)

    # ---------- superior
    U = Lot(svg, 620, 240)
    lot_base(U, "Andar de cima", "Salas (sobre o templo)")
    corridors(U)
    U.rect(0, 15, 20, 35, "#ffffff", extra='opacity="0.55"')
    U.text(10, 32, "Área externa", 13, 700, fill="#a39a88")
    U.text(10, 33.2, "(mesma do térreo)", 11, 500, fill="#a39a88")
    salas_floor(U)
    front_band(U, [("escada", 1, 4.5, None), ("elevador", 4.5, 6.5, None),
                   ("hall", 6.5, 13, "Circulação"), ("wc", 13, 19, None)])
    U.rect(8, 10.9, 2.5, 0.3, C["hall"])


def terreo_b(L):
    """Térreo do prédio (Opção B focada): salas, cozinha e cantina."""
    # circulação
    L.rect(7, 0, 2, 11, C["hall"])
    L.rect(1, 9, 18, 2, C["hall"])
    L.text(14, 10, "Corredor", 10, 600, fill="#8a7f6a")
    # salas (lado esquerdo)
    for i in range(3):
        L.room(1, i * 3, 6, 3, C["salas"], f"Sala {i + 1}", 12, dim=True)
        L.door(7, i * 3 + 1, 1, horizontal=False)
    # cozinha e cantina (lado direito)
    L.room(9, 0, 10, 3, C["cozinha"], "Cozinha", 13, dim=True)
    L.rect(9, 3, 10, 6, C["lanches"], C["parede"], 2.5)
    for tx in (11.4, 14, 16.6):
        for ty in (4.9, 7.5):
            L.table(tx, ty)
    L.text(14, 6.05, "Cantina", 12, 800, fill="#8a6522", extra='paint-order="stroke" stroke="#fbe2b2" stroke-width="6"')
    L.text(14, 6.6, "10 x 6 m", 9.5, 600, fill="#6f6a8f", extra='font-style="italic" paint-order="stroke" stroke="#fbe2b2" stroke-width="5"')
    L.rect(11, 2.85, 6, 0.3, "#8a5a33", rx=2)  # balcão de atendimento
    L.door(9, 1.0, 1.2, horizontal=False)  # cozinha -> corredor (serviço)
    L.door(9, 6.0, 1.6, horizontal=False)  # cantina -> corredor
    L.door(11, 9, 2.4)                     # cantina -> corredor horizontal
    # faixa da frente: hall, elevador, escada e banheiros (alinhados com o andar de cima)
    front_band(L, [("hall", 1, 7, "Hall de|entrada"), ("elevador", 7, 9, None),
                   ("escada", 9, 12.5, None), ("wc", 12.5, 19, None)])
    L.door(1.5, 11, 5)      # hall aberto para o corredor
    L.door(7.3, 11, 1.4)    # elevador
    L.door(9.4, 11, 2.7)    # escada
    for dx in (13.0, 15.2, 17.4):
        L.door(dx, 11, 1.2)
    L.door(2.5, 15, 3)      # entrada do prédio
    L.rect(1, 0, 18, 15, "none", C["parede"], 4)


def option_b(svg):
    # ---------- térreo
    L = Lot(svg, 110, 240)
    lot_base(L, "Térreo", "Salas, cantina, cozinha, rampa e estacionamento")
    corridors(L)
    # passagem/praça lateral até a porta das salas
    L.rect(0, 15, 6.4, 8, "url(#piso)")
    L.text(3.2, 19.6, "Entrada", 10.5, 700, fill="#7a705e")
    L.text(3.2, 20.5, "do prédio", 10.5, 700, fill="#7a705e")
    L.arrow(3.2, 22.4, 3.2, 21.2)
    L.arrow(3.2, 18.6, 3.2, 15.4)
    ramp(L)
    # passeio acessível ligando a calçada à rampa e à entrada do prédio
    L.rect(0, 23, 20, 2, "url(#piso)")
    L.sug(11, 24.65, "passeio de 2 m", 9)
    parking(L, 25, 25)
    L.arrow(1.7, 44, 1.7, 23.9)
    L.arrow(2.2, 23.8, 17.2, 23.8)
    L.arrow(18.25, 23.6, 18.25, 22.9)
    terreo_b(L)

    # ---------- superior
    U = Lot(svg, 620, 240)
    lot_base(U, "Andar de cima", "Templo (sobre as salas), com chegada pela rampa")
    corridors(U)
    U.rect(0, 15, 20, 35, "#ffffff", extra='opacity="0.55"')
    U.text(10, 34, "Área externa", 13, 700, fill="#a39a88")
    U.text(10, 35.2, "(mesma do térreo)", 11, 500, fill="#a39a88")
    ramp(U, top_level=True)
    templo_hall(U, 1, 19, 0)
    front_band(U, [("wc", 1, 7, None), ("elevador", 7, 9, None),
                   ("escada", 9, 12.5, None), ("hall", 12.5, 19, "Hall de|entrada")])
    U.door(17.5, 15, 1.5)
    U.door(13.5, 11, 4.5)
    U.door(7.1, 11, 1.8)
    U.door(9.2, 11, 3.1)


# ------------------------------------------------------------------ prancha
LEGEND = [
    ("Templo", C["templo"]),
    ("Altar", C["altar"]),
    ("Salas", C["salas"]),
    ("Banheiros", C["wc"]),
    ("Hall e circulação", C["hall"]),
    ("Escada", C["escada"]),
    ("Elevador", C["elevador"]),
    ("Cozinha", C["cozinha"]),
    ("Cantina (lanches)", C["lanches"]),
    ("Rampa", C["rampa"]),
    ("Estacionamento", C["asfalto"]),
    ("Calçadas e pisos", C["piso"]),
    ("Jardim", C["grama"]),
]


def sheet(option, heading, desc, notes, draw, use_ramp):
    svg = Svg()
    defs(svg)
    svg.add(f'<rect width="{W}" height="{H}" fill="#fbf9f4"/>')
    # cabeçalho
    svg.add(f'<rect width="{W}" height="104" fill="#2f3a4a"/>')
    svg.add(f'<text x="60" y="48" font-size="30" font-weight="800" fill="#ffffff">IMW ABC · Projeto 2027</text>')
    svg.add(f'<text x="60" y="80" font-size="17" font-weight="500" fill="#c9d3e0">Planta baixa simplificada · estudo para apresentação à liderança</text>')
    svg.add(f'<rect x="{W-330}" y="26" width="270" height="52" rx="26" fill="#e0b25a"/>')
    svg.add(f'<text x="{W-195}" y="53" font-size="22" font-weight="800" fill="#2f3a4a" text-anchor="middle" dominant-baseline="middle">{option}</text>')

    draw(svg)

    # coluna lateral
    x0 = 1120
    y = 180
    svg.add(f'<text x="{x0}" y="{y}" font-size="26" font-weight="800" fill="{C["texto"]}">{heading}</text>')
    y += 34
    for ln in desc:
        svg.add(f'<text x="{x0}" y="{y}" font-size="16" font-weight="500" fill="#5c5446">{ln}</text>')
        y += 24
    y += 22
    svg.add(f'<text x="{x0}" y="{y}" font-size="15" font-weight="800" fill="#8a7f6a" letter-spacing="2">LEGENDA</text>')
    y += 22
    items = [it for it in LEGEND if use_ramp or it[0] != "Rampa"]
    for i, (name, color) in enumerate(items):
        cx = x0 + (i % 2) * 300
        cy = y + (i // 2) * 34
        svg.add(f'<rect x="{cx}" y="{cy}" width="26" height="22" rx="5" fill="{color}" stroke="#7d725e" stroke-width="1"/>')
        svg.add(f'<text x="{cx+38}" y="{cy+12}" font-size="15" font-weight="500" fill="{C["texto"]}" dominant-baseline="middle">{name}</text>')
    y += ((len(items) + 1) // 2) * 34
    # medidas sugeridas
    svg.add(f'<text x="{x0}" y="{y+13}" font-size="15" font-weight="700" font-style="italic" fill="#6f6a8f" dominant-baseline="middle">4,5 x 5 m</text>')
    svg.add(f'<text x="{x0+90}" y="{y+13}" font-size="15" font-weight="500" fill="{C["texto"]}" dominant-baseline="middle">Medidas em roxo/itálico: sugeridas, a confirmar</text>')
    y += 34
    # símbolos
    svg.add(f'<rect x="{x0}" y="{y}" width="26" height="22" rx="5" fill="{C["pcd"]}"/>')
    svg.add(f'<text x="{x0+13}" y="{y+12}" font-size="15" fill="#fff" text-anchor="middle" dominant-baseline="middle" font-family="DejaVu Sans">♿</text>')
    svg.add(f'<text x="{x0+38}" y="{y+12}" font-size="15" font-weight="500" fill="{C["texto"]}" dominant-baseline="middle">Acessibilidade (vaga, banheiro, lugar no templo)</text>')
    y += 34
    svg.add(f'<rect x="{x0}" y="{y}" width="26" height="22" rx="5" fill="#e9a23b"/>')
    svg.add(f'<text x="{x0+38}" y="{y+12}" font-size="15" font-weight="500" fill="{C["texto"]}" dominant-baseline="middle">Vaga para idosos</text>')
    y += 56
    svg.add(f'<text x="{x0}" y="{y}" font-size="15" font-weight="800" fill="#8a7f6a" letter-spacing="2">DESTAQUES</text>')
    y += 10
    for note in notes:
        y += 26
        first = True
        for ln in note:
            if first:
                svg.add(f'<circle cx="{x0+6}" cy="{y-5}" r="4" fill="#e0b25a"/>')
            svg.add(f'<text x="{x0+20}" y="{y}" font-size="15" font-weight="500" fill="#4a4337">{ln}</text>')
            y += 21
            first = False
    # rodapé
    svg.add(f'<line x1="{x0}" y1="{H-120}" x2="{W-60}" y2="{H-120}" stroke="#d9d1c1" stroke-width="1.5"/>')
    foot = [
        "Terreno de 20 m x 50 m, desenhado em escala. Demais medidas são sugestões.",
        "Estudo preliminar para apresentação. Após a aprovação da",
        "liderança, o projeto será desenvolvido por arquiteto/engenheiro.",
    ]
    for i, ln in enumerate(foot):
        svg.add(f'<text x="{x0}" y="{H-90+i*22}" font-size="13.5" font-weight="500" fill="#8a7f6a">{ln}</text>')
    return svg.render()


def main():
    out = Path(__file__).parent
    a = sheet(
        "OPÇÃO A",
        "Templo embaixo, salas em cima",
        ["O templo fica no térreo, com entrada direta", "pela praça. As salas ficam no andar de cima."],
        [
            ["Entrada do templo no nível da rua, sem degraus."],
            ["Andar das salas atendido por escada e elevador."],
            ["Cozinha e lanches num canto lateral, fora do", "caminho de quem vai ao templo."],
            ["Estacionamento com vagas para pessoas com", "deficiência e idosos perto da entrada."],
            ["Banheiros acessíveis nos dois andares", "(norma de acessibilidade NBR 9050)."],
        ],
        option_a,
        use_ramp=False,
    )
    b = sheet(
        "OPÇÃO B",
        "Salas embaixo, templo em cima",
        ["No térreo ficam as salas, a cantina e a cozinha.", "O templo fica no andar de cima, com rampa e elevador."],
        [
            ["Rampa em zigue-zague, com inclinação suave", "e patamares de descanso (NBR 9050)."],
            ["Elevador e escada ligando os dois andares."],
            ["A rampa ocupa parte da área da frente, mas o", "estacionamento fica livre até a rua."],
            ["Cantina e cozinha dentro do prédio, sem ocupar", "o caminho da rampa nem da entrada."],
            ["Vagas para pessoas com deficiência e idosos", "perto da entrada."],
        ],
        option_b,
        use_ramp=True,
    )
    (out / "opcao-a.svg").write_text(a, encoding="utf-8")
    (out / "opcao-b.svg").write_text(b, encoding="utf-8")


if __name__ == "__main__":
    main()
