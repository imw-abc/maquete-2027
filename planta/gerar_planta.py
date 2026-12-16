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
        self.dim = None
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

    def turn(self, x, y, r=0.75):
        """Círculo de giro de cadeira de rodas (1,5 m de diâmetro)."""
        self.svg.add(f'<circle cx="{self.X(x):.1f}" cy="{self.Y(y):.1f}" r="{r*S:.1f}" fill="#3b78c2" fill-opacity="0.07" '
                     f'stroke="#3b78c2" stroke-width="1.4" stroke-dasharray="4 3"/>')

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
    """Cotas: terreno (cinza) e, em roxo/itálico, as medidas sugeridas."""
    cfg = getattr(L, "dim", None) or dict(bx0=1, bx1=19, bw="18 m (prédio)", depth=15)
    col = "#7d725e"
    yb = 53.6
    L.line(0, yb, 20, yb, col, 1.5)
    for x in (0, 20):
        L.line(x, yb - 0.5, x, yb + 0.5, col, 1.5)
        L.line(x, 50, x, yb + 0.5, col, 0.8, 'stroke-dasharray="3 3"')
    L.text(10, yb, "20 m", 14, 800, fill=col, extra='paint-order="stroke" stroke="#fbf9f4" stroke-width="10"')
    xl = -1.6
    L.line(xl, 0, xl, 50, col, 1.5)
    for y in (0, 50):
        L.line(xl - 0.5, y, xl + 0.5, y, col, 1.5)
    L.text(xl, 25, "50 m", 14, 800, fill=col, rotate=-90, extra='paint-order="stroke" stroke="#fbf9f4" stroke-width="10"')
    # medidas sugeridas
    sc = "#6f6a8f"
    xr, D = 21.4, cfg["depth"]
    L.line(xr, 0, xr, 50, sc, 1.2)
    for y in (0, D, 50):
        L.line(xr - 0.4, y, xr + 0.4, y, sc, 1.2)
    for txt, cy in ((f"{D} m", D / 2), (f"{50 - D} m", (50 + D) / 2)):
        L.svg.add(f'<rect x="{L.X(xr)-7:.0f}" y="{L.Y(cy)-22:.0f}" width="14" height="44" fill="#fbf9f4"/>')
        L.sug(xr, cy, txt, 12, rotate=-90)
    yt = -1.6
    L.line(cfg["bx0"], yt, cfg["bx1"], yt, sc, 1.2)
    for x in (cfg["bx0"], cfg["bx1"]):
        L.line(x, yt - 0.4, x, yt + 0.4, sc, 1.2)
    L.svg.add(f'<rect x="{L.X(10)-60:.0f}" y="{L.Y(yt)-9:.0f}" width="120" height="18" fill="#fbf9f4"/>')
    L.sug(10, yt, cfg["bw"], 11)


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


# ------------------------------------------------------------------ Opção B (templo ampliado)
BX0, BX1, BD = 1.5, 18.5, 24  # prédio: x 1,5-18,5 (17 m) e profundidade 24 m (medidas sugeridas)
PORTA_Y = 3.6                 # porta do átrio, no fim da rampa e da escada


def rampa_lateral(L):
    """Rampa na lateral esquerda: sobe da frente (rua) até o átrio, nos fundos.
    Inclinação 8,33% (1:12): 4 lances de 9 m (sobe 0,75 m cada), patamares de 1,5 m (NBR 9050)."""
    L.rect(0, 45.5, 1.5, 4.5, "url(#piso)")
    L.sug(0.75, 47.8, "início da rampa", 8.5, rotate=-90)
    lances = [(36.5, 45.5), (26, 35), (15.5, 24.5), (5, 14)]
    patamares = [(35, 36.5), (24.5, 26), (14, 15.5), (3.5, 5)]
    for y0, y1 in patamares:
        L.rect(0, y0, 1.5, y1 - y0, "#cfe6ee", "#4f93a8", 1.2)
    for n, (y0, y1) in enumerate(lances):
        L.rect(0, y0, 1.5, y1 - y0, C["rampa"], "#4f93a8", 1.2)
        yy = y0 + 0.6
        while yy < y1:
            L.line(0, yy, 1.5, yy, "#7fbccd", 0.8)
            yy += 0.6
        L.arrow(1.2, y1 - 0.4, 1.2, y0 + 0.4)
        L.sug(0.55, (y0 + y1) / 2, f"lance 9 m · +0,75 m", 8.5, rotate=-90)
    for k, (y0, y1) in enumerate(patamares):
        L.sug(0.75, (y0 + y1) / 2, f"+{0.75 * (k + 1):.2f}".replace(".", ",") if k < 3 else "+3,00", 8, rotate=-90)
    L.line(0.1, 3.5, 0.1, 45.5, "#1f5a6e", 2.2)   # corrimãos nos dois lados
    L.line(1.4, 3.5, 1.4, 45.5, "#1f5a6e", 2.2)
    L.text(0.75, 2.3, "RAMPA", 9, 800, fill="#2f6f84", rotate=-90, extra='letter-spacing="2"')


def escada_lateral(L):
    """Escada na lateral direita: 18 degraus (espelho ~17 cm, piso 30 cm), sobe da frente para os fundos."""
    L.rect(18.5, 10.4, 1.5, 1.2, "url(#piso)")
    L.rect(18.5, 3.5, 1.5, 1.5, "#d6cfbe", C["parede"], 2)
    L.rect(18.5, 5, 1.5, 5.4, C["escada"], C["parede"], 2.5)
    yy = 5.3
    while yy < 10.4:
        L.line(18.5, yy, 20, yy, "#9a8f7a", 1)
        yy += 0.3
    L.line(18.6, 5, 18.6, 10.4, "#5b5445", 2.2)   # corrimãos
    L.line(19.9, 5, 19.9, 10.4, "#5b5445", 2.2)
    L.arrow(19.25, 9.9, 19.25, 5.5)
    L.text(19.25, 7.7, "ESCADA", 9, 800, rotate=-90, extra='letter-spacing="2" paint-order="stroke" stroke="#e4ded1" stroke-width="5"')
    L.sug(19.25, 2.4, "18 degraus", 8.5, rotate=-90)


def parking_b(L):
    y0 = 27
    # calçada acessível ao lado da rampa
    L.rect(1.5, y0, 2, 50 - y0, "url(#piso)")
    L.text(2.1, 38, "Calçada de pedestres · 2 m", 10, 700, fill="#7a705e", rotate=-90)
    L.rect(3.5, y0, 15, 50 - y0, C["asfalto"])
    for yy in range(28, 50, 5):
        L.tree(19.25, yy + 0.5, 0.6)
    yy = y0 + 1.6
    while yy < 49:
        L.line(11, yy, 11, min(yy + 1.2, 49.5), "#ffffff", 2)
        yy += 2.4
    L.arrow(9.7, 49.6, 9.7, 45.6)
    L.arrow(12.3, 45.6, 12.3, 49.6)
    L.text(11, 47.2, "Entrada", 10, 800, fill="#5d6168")
    L.text(11, 48.0, "de veículos", 10, 800, fill="#5d6168")
    # fileira esquerda: vagas comuns + vaga PcD, faixa e idoso perto do início da rampa
    def slot(x0, y, kind=None, k=0):
        L.rect(x0, y, 5, 2.5, "none", "#ffffff", 2)
        if kind == "pcd":
            L.rect(x0 + 0.1, y + 0.1, 4.8, 2.3, C["pcd"], rx=3)
            L.pcd_symbol(x0 + 2.5, y + 1.25, 20)
        elif kind == "idoso":
            L.rect(x0 + 0.1, y + 0.1, 4.8, 2.3, "#e9a23b", rx=3)
            L.text(x0 + 2.5, y + 1.25, "IDOSO", 11, 800, fill="#ffffff")
        elif (k * 7 + int(x0)) % 3 != 0:
            L.car(x0 + 2.5, y + 1.25, True, ["#ffffff", "#f1f3f5", "#e7ecf2"][k % 3])
    for k in range(5):
        slot(3.5, 27.5 + 2.5 * k, None, k)
    slot(3.5, 40.0, "pcd")
    L.rect(3.5, 42.5, 5, 1.2, "url(#pcdfaixa)")
    slot(3.5, 43.7, "idoso")
    for k in range(1, 8):  # a 1ª vaga da direita cede lugar à reserva do elevador
        slot(13.5, 27.5 + 2.5 * k, None, k)
    L.sug(6, 49.2, "vagas 2,5 x 5 m", 8.5)
    L.sug(16, 49.2, "vagas 2,5 x 5 m", 8.5)
    L.sug(11, 27.9, "pista 5 m", 9)
    L.text(11, 36, "ESTACIONAMENTO", 12, 800, fill="#6b7078", rotate=-90,
           extra='letter-spacing="3" paint-order="stroke" stroke="#d5d8dc" stroke-width="10"')
    L.arrow(3.0, 45, 3.0, 28)
    # piso tátil: calçada -> início da rampa e calçada -> porta do hall
    tat = 'stroke-dasharray="1 4" stroke-linecap="round"'
    L.line(2.55, 49, 2.55, 24.4, "#e0a800", 3.2, tat)
    L.line(2.55, 46.6, 0.75, 46.6, "#e0a800", 3.2, tat)
    L.line(0.75, 46.6, 0.75, 45.7, "#e0a800", 3.2, tat)


def reserva_elevador(L):
    """Espaço externo reservado para um elevador futuro, junto ao início do caminho da escada."""
    L.rect(17.5, 27, 2.5, 3, "#e6e1f0", "#7a6fa8", 1.8, extra='stroke-dasharray="6 4"')
    L.line(17.5, 27, 20, 30, "#bdb4d8", 1)
    L.line(20, 27, 17.5, 30, "#bdb4d8", 1)
    for k, t in enumerate(("Reserva", "elevador", "(futuro)")):
        L.text(18.75, 27.7 + k * 0.7, t, 8.5, 700, fill="#4f4580",
               extra='paint-order="stroke" stroke="#e6e1f0" stroke-width="4"')


def terreo_b2(L):
    """Térreo: salas, cozinha e cantina, sob o templo."""
    # praça de entrada e caminho até a escada
    L.rect(BX0, BD, 18.5, 3, "url(#piso)")
    L.rect(18.5, 10.4, 1.5, BD - 10.4 + 3, "url(#piso)")
    L.text(11, 24.9, "Praça de entrada", 11, 700, fill="#7a705e")
    L.arrow(3.4, 26.3, 18.9, 26.3)
    L.arrow(19.25, 25.6, 19.25, 11.0)
    L.text(19.25, 18, "caminho até a escada", 8.5, 700, fill="#7a705e", rotate=-90)
    # circulação (corredores de 2 m)
    L.rect(8.5, 0, 2, 17.5, C["hall"])
    L.rect(BX0, 17.5, 17, 2, C["hall"])
    L.text(14, 18.5, "Corredor", 10, 600, fill="#8a7f6a")
    # salas do lado esquerdo (5) e do lado direito (2)
    for i in range(5):
        L.room(BX0, i * 3.5, 7, 3.5, C["salas"], f"Sala {i + 1}", 11, dim=True)
        L.door(8.5, i * 3.5 + 1.1, 1.2, horizontal=False)
    for k, y in enumerate((9.5, 13.5)):
        L.room(10.5, y, 8, 4, C["salas"], f"Sala {6 + k}", 11, dim=True)
        L.door(10.5, y + 1.4, 1.2, horizontal=False)
    # cozinha e cantina compactas
    L.room(10.5, 0, 8, 3.5, C["cozinha"], "Cozinha", 12, dim=True)
    L.rect(10.5, 3.5, 8, 6, C["lanches"], C["parede"], 2.5)
    for tx in (12.0, 14.5, 17.0):
        L.table(tx, 7.4)
    L.text(14.5, 4.7, "Cantina", 12, 800, fill="#8a6522")
    L.text(14.5, 5.3, "8 x 6 m", 9.5, 600, fill="#6f6a8f", extra='font-style="italic"')
    L.rect(12, 3.35, 5, 0.3, "#8a5a33", rx=2)  # balcão de atendimento
    L.door(10.5, 0.9, 1.2, horizontal=False)   # cozinha -> corredor (serviço)
    L.door(10.5, 6.2, 1.6, horizontal=False)   # cantina -> corredor
    # faixa da frente: hall, banheiros e depósito
    L.room(BX0, 19.5, 6.5, 4.5, C["hall"], "Hall de|entrada", 11)
    L.room(8, 19.5, 2, 4.5, C["wc"], "WC|masc.", 9.5)
    L.room(10, 19.5, 2, 4.5, C["wc"], "WC|fem.", 9.5)
    L.room(12, 19.5, 2, 4.5, "#bcd9f5", "", 9.5)
    L.rect(12, 19.5, 2, 4.5, "none", C["pcd"], 3.5)
    L.pcd_symbol(13, 20.5, 22, C["pcd"])
    L.text(13, 21.5, "WC PcD", 8.5, 800, fill="#1f4f8f")
    L.room(14, 19.5, 4.5, 4.5, "#ebe6d8", "Depósito", 10)
    L.door(2.0, 19.5, 5.0)                        # hall aberto para o corredor
    for dx in (8.4, 10.4, 12.4):
        L.door(dx, 19.5, 1.2)
    L.rect(BX0, 0, 17, BD, "none", C["parede"], 4)
    L.door(2.0, BD, 2.0)                        # entrada principal
    # giro de cadeira de rodas (1,5 m)
    L.turn(6.8, 22.9)
    L.turn(13, 22.8)
    L.turn(9.5, 18.5)
    # a entrada do hall fica em frente à calçada
    L.arrow(3.0, 28, 3.0, 24.4)


def templo_b2(L):
    """Andar de cima: templo invertido (altar voltado para a frente; entrada pelo átrio, nos fundos)."""
    L.rect(BX0, 0, 17, BD, C["templo"])
    L.rect(BX0, 0, 17, 7, C["hall"])
    L.text(10, 5.6, "Átrio de entrada", 11, 700, fill="#8a7f6a")
    L.room(BX0, 0, 3.5, 3, C["wc"], "WC|masc.", 9.5, 2)
    L.room(5, 0, 3.5, 3, C["wc"], "WC|fem.", 9.5, 2)
    L.room(8.5, 0, 2.5, 3, "#bcd9f5", "", 9.5, 2)
    L.rect(8.5, 0, 2.5, 3, "none", C["pcd"], 3.5)
    L.pcd_symbol(9.75, 0.6, 18, C["pcd"])
    L.text(9.75, 1.3, "WC PcD", 8.5, 800, fill="#1f4f8f")
    L.room(11, 0, 7.5, 3, "#efe0c0", "Som e|mídia", 9.5, 2)
    L.line(BX0, 7, 8.4, 7, C["parede"], 2.5)
    L.line(11.6, 7, BX0 + 17, 7, C["parede"], 2.5)
    # nave
    L.bench_block(2.6, 9.0, 8.2, 19.5)
    L.bench_block(11.0, 17.4, 8.2, 19.5)
    L.text(10, 14, "TEMPLO", 13, 900, fill="#b08a43", rotate=-90, extra='letter-spacing="3"')
    L.rect(2.6, 7.2, 1, 0.9, C["pcd"], rx=2)
    L.rect(13.0, 7.2, 1, 0.9, C["pcd"], rx=2)
    # sala das mamães (amamentação e fraldário), com vidro voltado para o templo
    L.room(14.5, 7, 4, 4.2, "#f6d5e3", None, 9.5, 2.5)
    L.line(14.5, 7.3, 14.5, 10.9, "#7fb6e6", 3.5, 'stroke-dasharray="6 3"')
    L.text(16.5, 7.65, "Sala das", 9, 800, fill="#8a3d62")
    L.text(16.5, 8.15, "mamães", 9, 800, fill="#8a3d62")
    L.sug(16.5, 8.65, "4 x 4 m", 8.5)
    for cx, cy in ((15.4, 10.2), (16.4, 10.5)):
        L.circle(cx, cy, 0.4, "#c98aa8", "#8a3d62", 1)
    L.rect(17.3, 9.1, 0.9, 0.6, "#e9c1d4", "#8a3d62", 1, rx=2)   # trocador
    L.circle(17.7, 10.4, 0.3, "#ffffff", "#8a3d62", 1)           # pia
    L.turn(16.0, 9.75)
    L.door(16.0, 7, 1.2)
    # altar voltado para a frente
    L.rect(5, 20.6, 10, 2.6, C["altar"], "#a97f2e", 1.5, rx=10)
    L.text(10, 21.9, "Altar", 13, 800, fill="#5b3e10")
    L.room(BX0, 20, 3.5, 4, "#efe0c0", "Sala|pastoral", 9.5, 2)
    L.room(15, 20, 3.5, 4, "#efe0c0", "Sala de|apoio", 9.5, 2)
    L.rect(BX0, 0, 17, BD, "none", C["parede"], 4)
    # portas do átrio: da rampa (esquerda) e da escada (direita)
    L.door(BX0, PORTA_Y, 1.3, horizontal=False)
    L.door(BX1, PORTA_Y, 1.3, horizontal=False)
    L.turn(9.75, 2.15)
    L.turn(3.2, PORTA_Y + 0.65)
    L.turn(16.8, PORTA_Y + 0.65)
    # lugares extras para cadeirantes, sem banco, junto ao corredor central
    for xx in (7.8, 11.0):
        L.rect(xx, 12.2, 1.2, 0.9, C["templo"])
        L.rect(xx, 12.2, 1.2, 0.9, C["pcd"], rx=2)
    L.arrow(0.9, PORTA_Y + 0.65, 2.6, PORTA_Y + 0.65)
    L.arrow(19.1, PORTA_Y + 0.65, 17.4, PORTA_Y + 0.65)


def option_b2(svg):
    cfg = dict(bx0=BX0, bx1=BX1, bw="17 m (prédio)", depth=BD)
    L = Lot(svg, 110, 240)
    L.dim = cfg
    lot_base(L, "Térreo", "Salas, cantina e cozinha, sob o templo")
    parking_b(L)
    terreo_b2(L)
    rampa_lateral(L)
    escada_lateral(L)
    reserva_elevador(L)

    U = Lot(svg, 620, 240)
    U.dim = cfg
    lot_base(U, "Andar de cima", "Templo com altar voltado para a frente")
    U.rect(0, BD, 20, 50 - BD, "#ffffff", extra='opacity="0.55"')
    U.text(10, 38, "Área externa", 13, 700, fill="#a39a88")
    U.text(10, 39.2, "(mesma do térreo)", 11, 500, fill="#a39a88")
    templo_b2(U)
    rampa_lateral(U)
    escada_lateral(U)
    reserva_elevador(U)
    U.text(10, BD + 0.9, "FRENTE", 10, 800, fill="#8a7f6a", extra='letter-spacing="3"')




# ------------------------------------------------------------------ prancha
LEGEND = [
    ("Templo", C["templo"]),
    ("Altar", C["altar"]),
    ("Salas", C["salas"]),
    ("Banheiros", C["wc"]),
    ("Banheiro p/ cadeirante", "#bcd9f5"),
    ("Sala das mamães", "#f6d5e3"),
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


def sheet(option, heading, desc, notes, draw, use_ramp, hide=(), rename=None):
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
    items = [it for it in LEGEND if (use_ramp or it[0] != "Rampa") and it[0] not in hide]
    items = [((rename or {}).get(n, n), c) for n, c in items]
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
    y += 34
    svg.add(f'<circle cx="{x0+13}" cy="{y+11}" r="11" fill="#3b78c2" fill-opacity="0.07" stroke="#3b78c2" stroke-width="1.4" stroke-dasharray="4 3"/>')
    svg.add(f'<text x="{x0+38}" y="{y+12}" font-size="15" font-weight="500" fill="{C["texto"]}" dominant-baseline="middle">Giro de cadeira de rodas (1,5 m)</text>')
    y += 34
    svg.add(f'<line x1="{x0}" y1="{y+11}" x2="{x0+26}" y2="{y+11}" stroke="#e0a800" stroke-width="3.2" stroke-dasharray="1 4" stroke-linecap="round"/>')
    svg.add(f'<text x="{x0+38}" y="{y+12}" font-size="15" font-weight="500" fill="{C["texto"]}" dominant-baseline="middle">Piso tátil (trajeto acessível)</text>')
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
        "Templo em cima, salas e cantina embaixo",
        ["O templo ocupa o andar de cima, com o altar voltado", "para a frente. Embaixo, no térreo, ficam as salas,", "a cantina e a cozinha."],
        [
            ["Rampa lateral e escada lateral levam ao átrio do", "templo, nos fundos."],
            ["Rampa 1:12 com corrimão nos dois lados, patamares", "e piso tátil no início (NBR 9050)."],
            ["Corredores de 2 m, portas de 1,2 m e espaço de giro", "de 1,5 m para cadeira de rodas."],
            ["Banheiro para cadeirante nos dois andares (em azul)", "e lugares para cadeirantes no templo."],
            ["Sala das mamães no andar do templo, com vidro para", "acompanhar o culto e fraldário."],
            ["Sem elevador por enquanto: reserva externa junto", "ao início da escada."],
        ],
        option_b2,
        use_ramp=True,
        rename={"Elevador": "Reserva de elevador (futuro)"},
    )
    (out / "opcao-a.svg").write_text(a, encoding="utf-8")
    (out / "opcao-b.svg").write_text(b, encoding="utf-8")


if __name__ == "__main__":
    main()
