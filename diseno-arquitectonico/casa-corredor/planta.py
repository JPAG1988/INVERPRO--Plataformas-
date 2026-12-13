"""Genera la lámina de planta de la Casa Corredor (SVG). Medidas en metros.

Uso: python3 planta.py  -> escribe planta.svg junto a este archivo.
"""
from pathlib import Path

S = 45          # px por metro
OX, OY = 50, 118  # margen de la planta en la lámina
ANCHO_LAMINA, ALTO_LAMINA = 1500, 1180

def X(x): return OX + (x + 1.2) * S          # la cubierta empieza en x = -1.2
def Y(y): return OY + (10.8 - y) * S         # norte arriba; la cubierta llega a y = 10.8

out = []
def add(s): out.append(s)

def rect(x0, y0, x1, y1, cls):
    add(f'<rect class="{cls}" x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{(x1-x0)*S:.1f}" height="{(y1-y0)*S:.1f}"/>')

def line(x0, y0, x1, y1, cls):
    add(f'<line class="{cls}" x1="{X(x0):.1f}" y1="{Y(y0):.1f}" x2="{X(x1):.1f}" y2="{Y(y1):.1f}"/>')

def text(x, y, s, cls="t", dy=0):
    add(f'<text class="{cls}" x="{X(x):.1f}" y="{Y(y)+dy:.1f}">{s}</text>')

def label(x, y, nombre, area):
    text(x, y, nombre, "rn", -4)
    text(x, y, f"{area:.1f} m²", "ra", 14)

# --- Muros exteriores: tramos macizos y vanos de vidrio por fachada ------------
E = 0.15  # espesor muro exterior
# (x0, y0, x1, y1, tipo)  tipo: m = macizo, v = vidrio
fachadas = [
    # Volumen social x 0–7.2, y 0–8.4
    (0, 0, 2.4, 0, "m"), (2.4, 0, 7.2, 0, "v"),
    (0, 8.4, 2.4, 8.4, "m"), (2.4, 8.4, 4.8, 8.4, "m"), (4.8, 8.4, 7.2, 8.4, "v"),
    (0, 0, 0, 8.4, "m"),
    (7.2, 0, 7.2, 1.2, "m"), (7.2, 1.2, 7.2, 7.2, "v"), (7.2, 7.2, 7.2, 8.4, "m"),
    # Volumen privado x 10.8–19.2, y 0–8.4
    (10.8, 0, 10.8, 0.6, "m"), (10.8, 0.6, 10.8, 3.0, "v"), (10.8, 3.0, 10.8, 3.6, "m"),
    (10.8, 3.6, 10.8, 4.8, "v"), (10.8, 4.8, 10.8, 8.4, "m"),
    (10.8, 0, 11.4, 0, "m"), (11.4, 0, 12.6, 0, "v"), (12.6, 0, 15.6, 0, "m"),
    (15.6, 0, 18.6, 0, "v"), (18.6, 0, 19.2, 0, "m"),
    (10.8, 8.4, 11.4, 8.4, "m"), (11.4, 8.4, 14.4, 8.4, "v"), (14.4, 8.4, 15.6, 8.4, "m"),
    (15.6, 8.4, 18.6, 8.4, "v"), (18.6, 8.4, 19.2, 8.4, "m"),
    (19.2, 0, 19.2, 4.8, "m"), (19.2, 4.8, 19.2, 7.8, "v"), (19.2, 7.8, 19.2, 8.4, "m"),
]

# --- Muros interiores (tramos), puertas como huecos -----------------------------
interiores = [
    # social: franja de servicios al occidente
    (0, 3.6, 2.4, 3.6), (0, 5.4, 2.4, 5.4),
    (2.4, 3.6, 2.4, 4.1), (2.4, 5.0, 2.4, 6.0), (2.4, 6.9, 2.4, 8.4),
    # privado: hall, habitaciones y suite
    (10.8, 3.6, 11.0, 3.6), (11.9, 3.6, 13.4, 3.6), (14.3, 3.6, 15.0, 3.6),
    (10.8, 4.8, 12.0, 4.8), (12.9, 4.8, 15.0, 4.8),
    (13.2, 0, 13.2, 3.6),
    (15.0, 0, 15.0, 3.6), (15.0, 4.8, 15.0, 8.4),
    (15.0, 2.4, 16.8, 2.4), (17.7, 2.4, 19.2, 2.4),
    (15.0, 3.6, 17.4, 3.6), (18.3, 3.6, 19.2, 3.6),
]

columnas_x = [0, 3.6, 7.2, 10.8, 15.0, 19.2]
columnas_y = [-2.4, 10.8]

add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{ANCHO_LAMINA}" height="{ALTO_LAMINA}" viewBox="0 0 {ANCHO_LAMINA} {ALTO_LAMINA}">')
add("""<style>
 text{font-family:Inter,'DejaVu Sans',sans-serif;fill:#1d2a26}
 .fondo{fill:#f6f3ec}
 .deck{fill:#e7dccb;stroke:none}
 .vol{fill:#ffffff;stroke:none}
 .corr{fill:#efe6d6;stroke:none}
 .cub{fill:none;stroke:#8a7f6c;stroke-width:1.2;stroke-dasharray:8 5}
 .val{stroke:#5e8fa8;stroke-width:1.4;stroke-dasharray:3 4}
 .m{stroke:#1d2a26;stroke-width:6.3;stroke-linecap:square}
 .v{stroke:#5e8fa8;stroke-width:2.4}
 .vb{stroke:#1d2a26;stroke-width:1}
 .i{stroke:#1d2a26;stroke-width:4.2;stroke-linecap:square}
 .col{fill:#1d2a26}
 .mob{fill:none;stroke:#9a9384;stroke-width:1.1}
 .brise{stroke:#8a5a33;stroke-width:3}
 .rn{font-size:13px;font-weight:600;text-anchor:middle;letter-spacing:.02em}
 .ra{font-size:11.5px;text-anchor:middle;fill:#5c665f}
 .t{font-size:12px}
 .cota{stroke:#5c665f;stroke-width:.9}
 .ct{font-size:11px;fill:#5c665f;text-anchor:middle}
 .tit{font-size:30px;font-weight:700;letter-spacing:.01em}
 .sub{font-size:14px;fill:#5c665f}
 .h{font-size:13px;font-weight:700;letter-spacing:.08em}
 .p{font-size:12.5px;fill:#33403b}
 .zona{font-size:11px;fill:#8a7f6c;text-anchor:middle;letter-spacing:.12em;font-weight:600}
</style>""")
add(f'<rect class="fondo" width="{ANCHO_LAMINA}" height="{ALTO_LAMINA}"/>')

# Plataforma / deck y volúmenes
rect(0, -2.4, 19.2, 10.8, "deck")
rect(7.2, 0, 10.8, 8.4, "corr")
rect(0, 0, 7.2, 8.4, "vol")
rect(10.8, 0, 19.2, 8.4, "vol")
# Contorno de la cubierta (proyección) y canal central de la cubierta mariposa
rect(-1.2, -2.4, 20.4, 10.8, "cub")
line(-1.2, 4.2, 20.4, 4.2, "val")

# Mobiliario (trazos finos)
def mob(x0, y0, x1, y1): rect(x0, y0, x1, y1, "mob")
mob(2.55, 7.65, 4.8, 8.25)          # mesón cocina
mob(3.0, 5.6, 5.4, 6.5)             # isla
mob(5.8, 4.45, 7.0, 5.85)            # comedor 6 puestos
mob(3.0, 0.5, 5.6, 1.4)             # sofá
mob(3.6, 1.8, 5.0, 2.5)             # mesa de centro
mob(0.3, 0.3, 2.1, 0.9)             # escritorio estudio
mob(0.3, 6.0, 2.1, 6.6)             # lavadero / despensa
mob(11.0, 0.2, 12.4, 2.2)           # cama hab 3 (doble)
mob(12.1, 5.6, 13.7, 7.6)           # cama hab 2
mob(16.3, 5.6, 18.1, 7.8)           # cama suite
mob(15.2, 2.55, 16.7, 3.15)         # vestier
mob(17.4, 0.3, 18.9, 1.1)           # tina / ducha suite
mob(0.4, -2.0, 2.4, -0.6)           # estar exterior / hamacas
mob(8.0, 2.4, 10.0, 5.6)            # mesa exterior corredor

# Muros y vanos
for x0, y0, x1, y1, t in fachadas:
    if t == "m":
        line(x0, y0, x1, y1, "m")
    else:
        # vidrio: doble línea fina
        if y0 == y1:
            line(x0, y0 - 0.04, x1, y1 - 0.04, "v"); line(x0, y0 + 0.04, x1, y1 + 0.04, "v")
        else:
            line(x0 - 0.04, y0, x1 - 0.04, y1, "v"); line(x0 + 0.04, y0, x1 + 0.04, y1, "v")
for x0, y0, x1, y1 in interiores:
    line(x0, y0, x1, y1, "i")

# Paneles corredizos de madera (brise) en galería sur
for x0 in (2.4, 3.6, 4.8, 15.6, 16.8):
    line(x0 + 0.05, -2.3, x0 + 1.15, -2.3, "brise")

# Columnas de los pórticos metálicos
for cx in columnas_x:
    for cy in columnas_y:
        rect(cx - 0.075, cy - 0.075, cx + 0.075, cy + 0.075, "col")

# Rótulos de espacios
label(4.6, 3.15, "SALA", 17.3)
label(3.9, 7.15, "COCINA", 11.5)
label(6.3, 6.4, "COMEDOR", 11.5)
label(1.2, 2.3, "ESTUDIO", 8.6)
label(1.2, 4.6, "BAÑO", 4.3)
label(1.2, 7.55, "ROPAS", 7.2)
text(1.2, 7.55, "y despensa", "ra", 28)
label(9.0, 7.2, "CORREDOR", 30.2)
text(9.0, 6.5, "terraza cubierta", "ra", 14)
label(12.0, 3.0, "HAB. 3", 8.6)
label(14.1, 2.0, "BAÑO 2", 6.5)
label(12.9, 4.25, "HALL", 5.0)
label(12.9, 5.25, "HAB. 2", 15.1)
label(17.1, 5.0, "SUITE", 20.2)
text(18.1, 2.95, "vestier 5.0 m²", "ra", 0)
label(16.3, 1.4, "BAÑO SUITE", 10.1)

text(9.6, -1.25, "GALERÍA SUR · DECK CUBIERTO", "zona")
text(9.6, 9.75, "GALERÍA NORTE · DECK CUBIERTO", "zona")
text(3.6, 8.75, "VOLUMEN SOCIAL", "zona")
text(15.0, 8.75, "VOLUMEN PRIVADO", "zona")

# Cotas generales
def cota_h(x0, x1, y, txt):
    line(x0, y, x1, y, "cota"); line(x0, y - 0.15, x0, y + 0.15, "cota"); line(x1, y - 0.15, x1, y + 0.15, "cota")
    add(f'<text class="ct" x="{(X(x0)+X(x1))/2:.1f}" y="{Y(y)-5:.1f}">{txt}</text>')
def cota_v(x, y0, y1, txt):
    line(x, y0, x, y1, "cota"); line(x - 0.15, y0, x + 0.15, y0, "cota"); line(x - 0.15, y1, x + 0.15, y1, "cota")
    add(f'<text class="ct" transform="rotate(-90 {X(x)-6:.1f} {(Y(y0)+Y(y1))/2:.1f})" x="{X(x)-6:.1f}" y="{(Y(y0)+Y(y1))/2:.1f}">{txt}</text>')
yb = -3.3
cota_h(0, 7.2, yb, "7.20"); cota_h(7.2, 10.8, yb, "3.60"); cota_h(10.8, 19.2, yb, "8.40")
cota_h(-1.2, 20.4, yb - 0.75, "21.60 cubierta")
cota_v(21.1, 0, 8.4, "8.40"); cota_v(21.1, -2.4, 0, "2.40"); cota_v(21.1, 8.4, 10.8, "2.40")

# Norte
nx, ny = X(19.6), 62
add(f'<g transform="translate({nx:.0f},{ny:.0f})"><circle r="17" fill="none" stroke="#1d2a26" stroke-width="1.2"/>'
    '<path d="M0,-14 L6,8 L0,4 L-6,8 Z" fill="#1d2a26"/><text y="-21" class="ct" style="font-weight:700;fill:#1d2a26">N</text></g>')

# Escala gráfica
sx, sy = 905, 1110
for k in range(5):
    add(f'<rect x="{sx + k*S:.1f}" y="{sy:.1f}" width="{S}" height="6" fill="{"#1d2a26" if k % 2 == 0 else "#f6f3ec"}" stroke="#1d2a26" stroke-width=".8"/>')
add(f'<text class="ct" x="{sx:.1f}" y="{sy+20:.1f}">0</text><text class="ct" x="{sx+5*S:.1f}" y="{sy+20:.1f}">5 m</text>')


# --- Corte transversal A-A (por el volumen social, mirando al oriente) ----------
BZ = 1090                       # línea de terreno en la lámina
def CX(y): return OX + (y + 2.4) * S
def CZ(z): return BZ - z * S
def cl(y0, z0, y1, z1, st): add(f'<line x1="{CX(y0):.1f}" y1="{CZ(z0):.1f}" x2="{CX(y1):.1f}" y2="{CZ(z1):.1f}" style="{st}"/>')
negro = "stroke:#1d2a26;stroke-width:2.4"
fino = "stroke:#1d2a26;stroke-width:1"
add(f'<text class="h" x="{OX}" y="{CZ(4.35)-28:.0f}">CORTE A-A · TRANSVERSAL</text>')
cl(-3.0, 0, 11.4, 0, "stroke:#8a7f6c;stroke-width:1.6")               # terreno
add(f'<rect x="{CX(-2.4):.1f}" y="{CZ(0.45):.1f}" width="{13.2*S:.1f}" height="{0.15*S:.1f}" fill="#cbbfa9" stroke="#1d2a26" stroke-width="1"/>')
for yy in (-2.4, 0, 4.2, 8.4, 10.8):                                    # dados / pilotes
    add(f'<rect x="{CX(yy)-5:.1f}" y="{CZ(0.30):.1f}" width="10" height="{0.30*S:.1f}" fill="#8a7f6c"/>')
for yy in (-2.4, 10.8):                                                 # columnas pórtico
    add(f'<rect x="{CX(yy)-3.4:.1f}" y="{CZ(4.20):.1f}" width="6.8" height="{3.75*S:.1f}" fill="#1d2a26"/>')
# cubierta mariposa (panel 15 cm)
pts_sup = [(-2.4, 4.35), (4.2, 3.45), (10.8, 4.35)]
pts_inf = [(10.8, 4.20), (4.2, 3.30), (-2.4, 4.20)]
poly = " ".join(f"{CX(a):.1f},{CZ(b):.1f}" for a, b in pts_sup + pts_inf)
add(f'<polygon points="{poly}" fill="#5c665f" stroke="#1d2a26" stroke-width="1"/>')
# muros: sur vidrio (sala), norte macizo con ventana alta; clerestorio de vidrio arriba
for yy, tipo in ((0, "v"), (8.4, "m")):
    if tipo == "m":
        add(f'<rect x="{CX(yy)-3.4:.1f}" y="{CZ(3.30):.1f}" width="6.8" height="{2.85*S:.1f}" fill="#1d2a26"/>')
    else:
        cl(yy, 0.45, yy, 3.30, "stroke:#5e8fa8;stroke-width:3")
    techo = 3.30 + 0.9 * abs(yy - 4.2) / 6.6
    cl(yy, 3.30, yy, techo, "stroke:#5e8fa8;stroke-width:3")           # clerestorio
cl(0, 3.30, 8.4, 3.30, "stroke:#1d2a26;stroke-width:1.2;stroke-dasharray:5 4")  # cielo / tensor
# persona para escala
px, pz = CX(6.9), CZ(0.45)
add(f'<g stroke="#1d2a26" stroke-width="1.3" fill="none"><circle cx="{px:.1f}" cy="{pz-1.6*S:.1f}" r="5"/>'
    f'<line x1="{px:.1f}" y1="{pz-1.48*S:.1f}" x2="{px:.1f}" y2="{pz-0.85*S:.1f}"/>'
    f'<line x1="{px:.1f}" y1="{pz-0.85*S:.1f}" x2="{px-7:.1f}" y2="{pz:.1f}"/><line x1="{px:.1f}" y1="{pz-0.85*S:.1f}" x2="{px+7:.1f}" y2="{pz:.1f}"/>'
    f'<line x1="{px-9:.1f}" y1="{pz-1.25*S:.1f}" x2="{px+9:.1f}" y2="{pz-1.25*S:.1f}"/></g>')
# flechas de ventilación cruzada y lluvia
add('<defs><marker id="fl" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="#5e8fa8"/></marker></defs>')
add(f'<path d="M{CX(-2.0):.1f},{CZ(1.6):.1f} C{CX(3):.1f},{CZ(1.3):.1f} {CX(5):.1f},{CZ(2.6):.1f} {CX(8.3):.1f},{CZ(3.55):.1f}" fill="none" stroke="#5e8fa8" stroke-width="1.6" stroke-dasharray="6 4" marker-end="url(#fl)"/>')
for k, t in enumerate(['Ventilación cruzada: el aire fresco entra', 'por la galería y el caliente sale por el', 'clerestorio bajo la cubierta mariposa.', 'El canal central lleva la lluvia a un tanque.']):
    add(f'<text class="p" x="{CX(13.6):.1f}" y="{CZ(2.6)+k*17:.1f}">{t}</text>')
add(f'<path d="M{CX(4.2):.1f},{CZ(3.30)+4:.1f} L{CX(4.2):.1f},{CZ(0.6):.1f}" stroke="#5e8fa8" stroke-width="1.2" stroke-dasharray="2 3"/>')
# niveles
for z, t in ((0.45, "N +0.45 piso"), (3.30, "N +3.30 canal"), (4.35, "N +4.35 alero")):
    cl(10.8, z, 11.6, z, fino)
    add(f'<text class="ct" style="text-anchor:start" x="{CX(11.7):.1f}" y="{CZ(z)+4:.1f}">{t}</text>')
add(f'<text class="ra" x="{CX(-1.2):.1f}" y="{CZ(-0.35):.1f}">galería 2.40</text>')
add(f'<text class="ra" x="{CX(4.2):.1f}" y="{CZ(-0.35):.1f}">volumen 8.40 · una crujía</text>')
add(f'<text class="ra" x="{CX(9.6):.1f}" y="{CZ(-0.35):.1f}">galería 2.40</text>')


# Marca del corte A-A en planta
for yy, dy in ((-2.95, 14), (10.4, 0)):
    add(f'<text class="h" x="{X(5.0):.1f}" y="{Y(yy)+dy:.1f}" style="text-anchor:middle">A</text>')
line(5.0, -2.75, 5.0, -2.45, "cota"); line(5.0, 10.55, 5.0, 10.75, "cota")

# Claves de funcionalidad
ky = 875
add(f'<text class="h" x="1085" y="{ky}">CLAVES DE FUNCIONALIDAD</text>')
for k, t in enumerate(["• Hab. 3 con puerta propia al corredor: estudio,",
                       "   huéspedes o cuarto para arrendar.",
                       "• Servicios al occidente: frenan el sol de la tarde.",
                       "• Cocina abierta con isla, unida al corredor.",
                       "• Suite con vestier de paso y baño con patio.",
                       "• Módulo de 3.60 m: crece sin obra pesada."]):
    add(f'<text class="p" x="1085" y="{ky + 22 + k*18}">{t}</text>')

# Encabezado
add('<text class="tit" x="60" y="62">CASA CORREDOR</text>')
add('<text class="sub" x="62" y="88">Bosquejo de anteproyecto · Casa campestre de un piso en estructura metálica · 131 m² · Nuevo Horizonte, Yopal</text>')

# Columna lateral: concepto, cuadro de áreas, referentes
cx0 = 1085
def ptxt(y, s, cls="p"): add(f'<text class="{cls}" x="{cx0}" y="{y}">{s}</text>')
y = 150
ptxt(y, "CONCEPTO", "h"); y += 24
for s in ["Dos volúmenes —social y privado— bajo una sola",
          "cubierta metálica en mariposa, separados por un",
          "corredor abierto: el zaguán de la casa llanera",
          "llevado a acero. Planta de una crujía para",
          "ventilación cruzada, piso elevado 45 cm, aleros y",
          "galerías de 2.40 m que dan sombra todo el día."]:
    ptxt(y, s); y += 18
y += 18
ptxt(y, "CUADRO DE ÁREAS", "h"); y += 22
filas = [("Volumen social", "60.5"), ("Volumen privado", "70.6"),
         ("Área construida cerrada", "131.1"), ("Corredor cubierto", "30.2"),
         ("Galerías norte y sur (deck)", "92.2"), ("Cubierta total", "285.1")]
for i, (k, v) in enumerate(filas):
    peso = "font-weight:700;" if i == 2 else ""
    add(f'<text class="p" style="{peso}" x="{cx0}" y="{y}">{k}</text><text class="p" style="{peso}text-anchor:end" x="{cx0+375}" y="{y}">{v} m²</text>')
    add(f'<line x1="{cx0}" y1="{y+6}" x2="{cx0+375}" y2="{y+6}" stroke="#d8d0c2" stroke-width=".8"/>')
    y += 22
y += 4
ptxt(y, "Costo construcción cerrada: 131 m² × $2.000.000 ≈ $262 M"); y += 18
ptxt(y, "Terrazas y cubierta extra: se cotizan aparte (ver notas)."); y += 30
ptxt(y, "SISTEMA CONSTRUCTIVO", "h"); y += 22
for s in ["• Pórticos en perfil metálico cada 3.60–4.20 m,",
          "   columnas tubulares 150×150 mm.",
          "• Cubierta: panel sándwich termoacústico sobre",
          "   correas en C, canal central a tanque de lluvias.",
          "• Muros: steel framing, fibrocemento exterior,",
          "   drywall interior, aislamiento en lana mineral.",
          "• Piso elevado sobre dados: aire bajo la casa."]:
    ptxt(y, s); y += 18
y += 18
ptxt(y, "REFERENTES (PRINCIPIOS, NO COPIA)", "h"); y += 22
for s in ["• Glenn Murcutt: tocar la tierra con suavidad,",
          "   gran cubierta, ventilación y sombra.",
          "• Charles y Ray Eames: perfiles estándar, módulo.",
          "• Mies van der Rohe: planta libre y núcleo de servicios.",
          "• Marcio Kogan / Studio MK27: paneles corredizos",
          "   de madera, interior y exterior continuos.",
          "• Casa de hato llanera: el corredor como centro."]:
    ptxt(y, s); y += 18

add(f'<text class="sub" x="60" y="{ALTO_LAMINA-28}" style="font-size:11.5px">Bosquejo conceptual sin valor para licencia. Normas supuestas (ocupación 30%, 1 piso, retiros 5/3 m) por confirmar con la licencia de parcelación. Planos de licencia y diseño estructural (NSR-10) los firma un profesional matriculado.</text>')
add('</svg>')

Path(__file__).with_name("planta.svg").write_text("\n".join(o for o in out if o), encoding="utf-8")
print("ok")
