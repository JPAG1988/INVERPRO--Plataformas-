"""Geometría de la Casa Corredor para las vistas 3D (modelo.json). Medidas en metros.

Ejes: x hacia el oriente (largo de la casa), y hacia el norte, z hacia arriba; z = 0 es el terreno.
Cada pieza lleva una capa, que las vistas usan para mostrar u ocultar y para la explotada.

Uso: python3 modelo.py  -> escribe modelo.json junto a este archivo.
"""
import json
from pathlib import Path

piezas = []

def caja(capa, mat, x0, y0, z0, x1, y1, z1, nombre=""):
    piezas.append({"t": "box", "capa": capa, "mat": mat, "n": nombre,
                   "a": [round(min(x0, x1), 4), round(min(y0, y1), 4), round(min(z0, z1), 4)],
                   "b": [round(max(x0, x1), 4), round(max(y0, y1), 4), round(max(z0, z1), 4)]})

def hexa(capa, mat, pts, nombre=""):
    """Sólido de 8 vértices: 4 de abajo (antihorario visto desde arriba) y los 4 de arriba."""
    piezas.append({"t": "hexa", "capa": capa, "mat": mat, "n": nombre,
                   "p": [[round(c, 4) for c in p] for p in pts]})

# ---------------------------------------------------------------- niveles
DADO = 0.15        # dado de concreto sobre el terreno
VIGA_PISO = 0.20   # perfil C 200 de la estructura de piso
FL = 0.45          # piso terminado
TOP = 3.25         # remate de muros
E = 0.15           # espesor muro exterior (steel framing 89 mm + forros)
PANEL = 0.10       # panel sándwich de cubierta
CORREA = 0.15      # correa en C 150
VIGA = 0.25        # viga inclinada del pórtico (IPE 220 + platina)
ZV, ZB = 3.80, 4.70  # cara superior de la cubierta en el canal (y = 4.2) y en el borde

def zt(y):  # cara superior de la cubierta mariposa
    return ZV + (ZB - ZV) * abs(y - 4.2) / 6.6

def z_bajo_viga(y):
    return zt(y) - PANEL - CORREA - VIGA

PORTICOS = [0.0, 3.6, 7.2, 10.8, 15.0, 19.2]
XC0, XC1 = -1.2, 20.4      # cubierta con alero de 1.20 en los extremos
YC0, YC1 = -2.4, 10.8      # galerías de 2.40 al sur y al norte

# ---------------------------------------------------------------- terreno
caja("terreno", "pasto", -14, -12, -0.03, 34, 22, 0.0)
caja("terreno", "grava", 6.6, -9.0, -0.02, 11.4, -2.4, 0.005, "Sendero de acceso")

# ---------------------------------------------------------------- cimentación y piso
ys_dado = [-2.33, 0.0, 2.1, 4.2, 6.3, 8.4, 10.73]
xs_dado = [0.07 + i * (19.06 / 8) for i in range(9)]
for x in xs_dado:
    for y in ys_dado:
        caja("dados", "concreto", x - 0.15, y - 0.15, 0, x + 0.15, y + 0.15, DADO, "Dado 30x30")
for y in ys_dado:  # vigas de piso en C 200 a lo largo de x
    caja("piso_estructura", "acero", 0.0, y - 0.05, DADO, 19.2, y + 0.05, DADO + VIGA_PISO, "Viga de piso C200")
for x in [0.0 + 1.2 * i for i in range(17)]:  # viguetas de piso a lo largo de y
    caja("piso_estructura", "acero_claro", x, -2.4, DADO + VIGA_PISO, min(x + 0.06, 19.2), 10.8, FL - 0.06, "Vigueta C100")
caja("plataforma", "deck", 0, YC0, FL - 0.06, 19.2, YC1, FL, "Entrepiso y acabado")

# ---------------------------------------------------------------- pórticos metálicos
for x in PORTICOS:
    xa = min(max(x - 0.075, 0.0), 19.05)
    for y in (YC0, 0.0, 8.4, YC1):
        ya = min(max(y - 0.075, YC0), YC1 - 0.15)
        caja("estructura", "acero", xa, ya, FL, xa + 0.15, ya + 0.15, z_bajo_viga(y + (0.075 if y == YC0 else -0.075 if y == YC1 else 0)), "Columna tubular 150x150")
    # vigas inclinadas (dos tramos que se encuentran en el canal)
    for y0, y1 in ((YC0, 4.2), (4.2, YC1)):
        xb = xa + 0.11
        bot = [(xa + 0.02, y0, z_bajo_viga(y0)), (xb + 0.02, y0, z_bajo_viga(y0)),
               (xb + 0.02, y1, z_bajo_viga(y1)), (xa + 0.02, y1, z_bajo_viga(y1))]
        top = [(p[0], p[1], p[2] + VIGA) for p in bot]
        hexa("estructura", "acero", bot + top, "Viga IPE 220")
# vigas de borde (amarre longitudinal de las columnas de galería)
for y0 in (YC0, YC1 - 0.15):
    yy = y0 + 0.075
    caja("estructura", "acero", 0.0, y0, z_bajo_viga(yy) - 0.20, 19.2, y0 + 0.15, z_bajo_viga(yy), "Viga de amarre")

# correas en C 150 a lo largo de x
ys_correa = [YC0 + 0.05 + i * ((YC1 - YC0 - 0.1) / 12) for i in range(13)]
for y in ys_correa:
    z1 = zt(y) - PANEL
    caja("correas", "acero_claro", XC0, y - 0.035, z1 - CORREA, XC1, y + 0.035, z1, "Correa C150")

# ---------------------------------------------------------------- cubierta mariposa
for y0, y1, n in ((YC0, 4.2, "Faldón sur"), (4.2, YC1, "Faldón norte")):
    bot = [(XC0, y0, zt(y0) - PANEL), (XC1, y0, zt(y0) - PANEL), (XC1, y1, zt(y1) - PANEL), (XC0, y1, zt(y1) - PANEL)]
    hexa("cubierta", "cubierta", bot + [(p[0], p[1], p[2] + PANEL) for p in bot], n)
caja("cubierta", "galvanizado", XC0, 3.95, ZV - 0.16, XC1 + 0.3, 4.45, ZV + 0.01, "Canal central")
caja("cubierta", "galvanizado", XC1 + 0.12, 4.13, 1.8, XC1 + 0.24, 4.27, ZV - 0.16, "Bajante")
caja("tanque", "tanque", XC1 - 0.4, 3.6, 0.0, XC1 + 0.8, 4.8, 1.8, "Tanque de aguas lluvias")
# fascia perimetral
for y0 in (YC0 - 0.02, YC1 - 0.02):
    yy = YC0 if y0 < 0 else YC1
    caja("cubierta", "acero", XC0, y0, zt(yy) - PANEL - CORREA, XC1, y0 + 0.04, zt(yy) + 0.02, "Fascia")

# ---------------------------------------------------------------- fachadas
fachadas = [
    # volumen social x 0–7.2
    (0, 0, 2.4, 0, "m"), (2.4, 0, 7.2, 0, "v"),
    (0, 8.4, 4.8, 8.4, "m"), (4.8, 8.4, 7.2, 8.4, "v"),
    (0, 0, 0, 8.4, "m"),
    (7.2, 0, 7.2, 1.2, "m"), (7.2, 1.2, 7.2, 7.2, "v"), (7.2, 7.2, 7.2, 8.4, "m"),
    # volumen privado x 10.8–19.2
    (10.8, 0, 10.8, 0.6, "m"), (10.8, 0.6, 10.8, 3.0, "v"), (10.8, 3.0, 10.8, 3.6, "m"),
    (10.8, 3.6, 10.8, 4.8, "v"), (10.8, 4.8, 10.8, 8.4, "m"),
    (10.8, 0, 11.4, 0, "m"), (11.4, 0, 12.6, 0, "v"), (12.6, 0, 15.6, 0, "m"),
    (15.6, 0, 18.6, 0, "v"), (18.6, 0, 19.2, 0, "m"),
    (10.8, 8.4, 11.4, 8.4, "m"), (11.4, 8.4, 14.4, 8.4, "v"), (14.4, 8.4, 15.6, 8.4, "m"),
    (15.6, 8.4, 18.6, 8.4, "v"), (18.6, 8.4, 19.2, 8.4, "m"),
    (19.2, 0, 19.2, 4.8, "m"), (19.2, 4.8, 19.2, 7.8, "v"), (19.2, 7.8, 19.2, 8.4, "m"),
]
for x0, y0, x1, y1, t in fachadas:
    if y0 == y1:
        ya, yb = (0, E) if y0 == 0 else (8.4 - E, 8.4)
        if t == "m":
            caja("muros", "muro", x0, ya, FL, x1, yb, TOP, "Muro steel framing")
        else:
            caja("vidrio", "vidrio", x0, ya + 0.06, FL, x1, ya + 0.09, TOP - 0.08)
            caja("muros", "acero", x0, ya, TOP - 0.08, x1, yb, TOP, "Viga cinta")
            # parales de la ventanería cada 1.2 m
            n = round((x1 - x0) / 1.2)
            for k in range(n + 1):
                xx = x0 + k * (x1 - x0) / n
                caja("muros", "acero", xx - 0.025, ya + 0.04, FL, xx + 0.025, ya + 0.11, TOP - 0.08)
    else:
        xa, xb = (x0, x0 + E) if x0 in (0, 10.8) else (x0 - E, x0)
        ya, yb = max(y0, E), min(y1, 8.4 - E)
        if t == "m":
            caja("muros", "muro", xa, ya, FL, xb, yb, TOP, "Muro steel framing")
        else:
            caja("vidrio", "vidrio", xa + 0.06, ya, FL, xa + 0.09, yb, TOP - 0.08)
            caja("muros", "acero", xa, ya, TOP - 0.08, xb, yb, TOP, "Viga cinta")
            n = max(1, round((yb - ya) / 1.2))
            for k in range(n + 1):
                yy = ya + k * (yb - ya) / n
                caja("muros", "acero", xa + 0.04, yy - 0.025, FL, xa + 0.11, yy + 0.025, TOP - 0.08)

# clerestorio: vidrio entre el remate de muros y las vigas, en las fachadas largas
for xa, xb in ((0, 7.2), (10.8, 19.2)):
    caja("vidrio", "vidrio", xa, 0.06, TOP, xb, 0.09, z_bajo_viga(0.0) - 0.02, "Clerestorio sur")
    caja("vidrio", "vidrio", xa, 8.31, TOP, xb, 8.34, z_bajo_viga(8.4) - 0.02, "Clerestorio norte")
# cielo raso de madera siguiendo las vigas (solo como plano bajo la cubierta, dentro de los volúmenes)
for xa, xb in ((0.15, 7.05), (10.95, 19.05)):
    for y0, y1 in ((0.15, 4.2), (4.2, 8.25)):
        bot = [(xa, y0, z_bajo_viga(y0) - 0.02), (xb, y0, z_bajo_viga(y0) - 0.02),
               (xb, y1, z_bajo_viga(y1) - 0.02), (xa, y1, z_bajo_viga(y1) - 0.02)]
        hexa("cielo", "cielo", bot + [(p[0], p[1], p[2] + 0.02) for p in bot], "Cielo en madera")

# ---------------------------------------------------------------- muros interiores
H = 0.05
interiores = [
    ("x", 3.6, 0.15, 2.35), ("x", 5.4, 0.15, 2.35),
    ("y", 2.4, 3.65, 4.1), ("y", 2.4, 5.0, 6.0), ("y", 2.4, 6.9, 8.25),
    ("x", 3.6, 10.95, 11.0), ("x", 3.6, 11.9, 13.4), ("x", 3.6, 14.3, 14.95),
    ("x", 4.8, 10.95, 12.0), ("x", 4.8, 12.9, 14.95),
    ("y", 13.2, 0.15, 3.55), ("y", 15.0, 0.15, 3.65), ("y", 15.0, 4.75, 8.25),
    ("x", 2.4, 15.05, 16.8), ("x", 2.4, 17.7, 19.05),
    ("x", 3.6, 15.05, 17.4), ("x", 3.6, 18.3, 19.05),
]
for ax, c, a, b in interiores:
    if ax == "x":
        caja("interiores", "drywall", a, c - H, FL, b, c + H, TOP)
    else:
        caja("interiores", "drywall", c - H, a, FL, c + H, b, TOP)

# ---------------------------------------------------------------- paneles brise en la galería sur
for x0 in (2.45, 3.65, 4.85, 15.65, 16.85):
    zt_riel = z_bajo_viga(YC0) - 0.22
    caja("brise", "madera", x0, -2.22, FL, x0 + 1.1, -2.16, FL + 0.05)
    caja("brise", "madera", x0, -2.22, zt_riel - 0.05, x0 + 1.1, -2.16, zt_riel)
    for s in range(11):
        xs = x0 + 0.03 + s * 0.1
        caja("brise", "madera", xs, -2.22, FL + 0.05, xs + 0.045, -2.16, zt_riel - 0.05)

# ---------------------------------------------------------------- mobiliario
muebles = [
    ("Mesón cocina", 2.55, 7.65, 4.8, 8.25, 0.9, "mueble"), ("Isla", 3.0, 5.6, 5.4, 6.5, 0.9, "mueble"),
    ("Mesa comedor", 5.8, 4.45, 7.0, 5.85, 0.75, "madera"), ("Sofá", 3.0, 0.5, 5.6, 1.4, 0.45, "tela"),
    ("Mesa centro", 3.6, 1.8, 5.0, 2.5, 0.40, "madera"), ("Escritorio", 0.3, 0.3, 2.1, 0.9, 0.75, "madera"),
    ("Lavadero", 0.3, 6.0, 2.1, 6.6, 0.9, "mueble"), ("Cama hab 3", 11.0, 0.2, 12.4, 2.2, 0.5, "tela"),
    ("Cama hab 2", 12.1, 5.6, 13.7, 7.6, 0.5, "tela"), ("Cama suite", 16.3, 5.6, 18.1, 7.8, 0.5, "tela"),
    ("Closet", 15.2, 2.55, 16.7, 3.15, 2.2, "madera"), ("Tina", 17.4, 0.3, 18.9, 1.1, 0.55, "mueble"),
    ("Mesa corredor", 8.0, 2.4, 10.0, 5.6, 0.75, "madera"), ("Banca 1", 7.55, 2.6, 7.9, 5.4, 0.45, "madera"),
    ("Banca 2", 10.1, 2.6, 10.45, 5.4, 0.45, "madera"), ("Estar exterior", 0.4, -2.0, 2.4, -0.6, 0.42, "tela"),
]
for n, x0, y0, x1, y1, h, m in muebles:
    caja("mobiliario", m, x0, y0, FL, x1, y1, FL + h, n)

# árboles de referencia (copa cúbica simplificada, solo para escala)
for (x, y, s) in ((-7.5, 7.0, 3.4), (27.0, -1.5, 2.8), (-4.0, 15.5, 3.8), (15.5, 19.5, 3.2), (31.0, -7.0, 2.6), (-9.5, -3.0, 2.6)):
    caja("arboles", "tronco", x - 0.12, y - 0.12, 0, x + 0.12, y + 0.12, 2.2)
    caja("arboles", "copa", x - s / 2, y - s / 2, 2.0, x + s / 2, y + s / 2, 2.0 + s * 0.85)

datos = {"niveles": {"FL": FL, "TOP": TOP, "ZV": ZV, "ZB": ZB}, "piezas": piezas}
Path(__file__).with_name("modelo.json").write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
print(len(piezas), "piezas")
