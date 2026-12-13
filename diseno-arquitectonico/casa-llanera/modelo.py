"""Geometría de la Casa Llanera, opciones 1 (compacta) y 2 (con zaguán). Medidas en metros.

Sistema: muros de mampostería confinada (bloque de 15 cm, columnetas y vigas de amarre),
cubierta a dos aguas en teja termoacústica sobre correas en C apoyadas en los muros,
galería con columnas y vigas de madera, piso en placa sobre relleno.
Ejes: x a lo largo de la casa (oriente), y hacia el norte, z arriba; la fachada principal (galería) mira al sur.

Uso: python3 modelo.py -> escribe modelo-op1.json y modelo-op2.json; importar OPCIONES para las láminas.
"""
import json
from pathlib import Path

D = 8.4            # fondo de la casa
FL = 0.40          # piso terminado sobre el terreno
GAL = 2.4          # fondo de la galería
YR = 3.0           # cumbrera
PEND = 0.25        # pendiente de la cubierta (25 %)
ZR = 4.55          # cara superior de la teja en la cumbrera
TEJA, CORREA = 0.05, 0.15
E, EI = 0.15, 0.10  # muro exterior y portante / tabique interior
VENT = (1.0, 2.3)   # antepecho y dintel de ventanas (sobre el piso)
PUERTA = 2.3
Y_ALERO_S, Y_ALERO_N, ALERO_X = -2.8, 9.2, 0.6

def zr(y):                       # cara superior de la teja
    return ZR - PEND * abs(y - YR)
def zm(y):                       # remate del muro (apoyo de correas)
    return zr(y) - TEJA - CORREA

OPCIONES = {
    "op1": {
        "nombre": "Opción 1 · Casa llanera compacta",
        "L": 15.6,
        "volumenes": [(0.0, 15.6)],
        "apoyos": [0.0, 3.6, 8.4, 12.0, 15.6],          # muros portantes transversales (culatas y muros interiores)
        "fachada_sur": [(0, 0.9, "m"), (0.9, 2.7, "v"), (2.7, 4.2, "m"), (4.2, 7.8, "p"), (7.8, 9.3, "m"),
                        (9.3, 11.1, "p"), (11.1, 12.9, "m"), (12.9, 14.7, "v"), (14.7, 15.6, "m")],
        "fachada_norte": [(0, 0.4, "m"), (0.4, 1.2, "p"), (1.2, 2.3, "m"), (2.3, 3.1, "v"), (3.1, 4.8, "m"),
                          (4.8, 7.2, "p"), (7.2, 9.3, "m"), (9.3, 11.1, "v"), (11.1, 12.3, "m"), (12.3, 13.2, "v"),
                          (13.2, 14.3, "m"), (14.3, 15.2, "v"), (15.2, 15.6, "m")],
        # muros a lo largo de y: x -> tramos (y0, y1, tipo)  tipo m macizo, v ventana, p puerta, o vano abierto
        "muros_y": {
            0.0: [(0, 8.4, "m")],
            3.6: [(0, 0.3, "m"), (0.3, 5.1, "o"), (5.1, 8.4, "m")],
            8.4: [(0, 3.75, "m"), (3.75, 4.65, "o"), (4.65, 8.4, "m")],
            12.0: [(0, 3.75, "m"), (3.75, 4.65, "o"), (4.65, 8.4, "m")],
            15.6: [(0, 1.0, "m"), (1.0, 2.6, "v"), (2.6, 8.4, "m")],
        },
        "tabiques": [  # (eje, coord, a, b) tabiques de 10 cm hasta 2.70 m
            ("x", 5.4, 0.15, 0.5), ("x", 5.4, 1.3, 2.3), ("x", 5.4, 3.0, 3.525),
            ("y", 1.8, 5.45, 8.25),
            ("x", 3.6, 8.475, 10.8), ("x", 3.6, 11.7, 11.925),
            ("x", 4.8, 8.475, 9.0), ("x", 4.8, 9.9, 11.925),
            ("x", 3.6, 12.075, 12.4), ("x", 3.6, 13.3, 14.2), ("x", 3.6, 15.1, 15.45),
            ("y", 13.5, 3.65, 4.75),
            ("x", 4.8, 12.075, 12.3), ("x", 4.8, 13.2, 14.4), ("x", 4.8, 15.2, 15.45),
            ("y", 13.5, 4.85, 8.25),
        ],
        "columnas": [0.0, 3.6, 8.4, 12.0, 15.6],
        "espacios": [  # (nombre, x0, y0, x1, y1)
            ("COCINA", 0, 0, 3.6, 5.4), ("ROPAS", 0, 5.4, 1.8, 8.4), ("BAÑO", 1.8, 5.4, 3.6, 8.4),
            ("SALA · COMEDOR", 3.6, 0, 8.4, 8.4), ("HAB. 3", 8.4, 0, 12.0, 3.6), ("HALL", 8.4, 3.6, 13.5, 4.8),
            ("HAB. 2", 8.4, 4.8, 12.0, 8.4), ("SUITE", 12.0, 0, 15.6, 3.6), ("VESTIER", 13.5, 3.6, 15.6, 4.8),
            ("BAÑO 2", 12.0, 4.8, 13.5, 8.4), ("BAÑO SUITE", 13.5, 4.8, 15.6, 8.4)],
        "muebles": [
            ("Mesón", 0.15, 0.6, 0.75, 4.2, 0.9, "mueble"), ("Isla", 1.6, 1.6, 2.5, 3.8, 0.9, "mueble"),
            ("Comedor", 4.4, 4.9, 6.0, 6.3, 0.75, "madera"), ("Sofá", 5.2, 0.6, 7.6, 1.5, 0.45, "tela"),
            ("Mesa centro", 5.7, 2.0, 7.1, 2.7, 0.4, "madera"), ("Cama hab 3", 9.4, 0.3, 11.0, 2.3, 0.5, "tela"),
            ("Cama hab 2", 9.4, 6.2, 11.0, 8.2, 0.5, "tela"), ("Cama suite", 12.9, 0.3, 14.7, 2.4, 0.5, "tela")],
    },
    "op2": {
        "nombre": "Opción 2 · Casa con zaguán",
        "L": 18.6,
        "volumenes": [(0.0, 7.2), (10.2, 18.6)],
        "apoyos": [0.0, 3.6, 7.2, 10.2, 14.4, 18.6],
        "fachada_sur": [(0, 0.9, "m"), (0.9, 2.7, "v"), (2.7, 4.2, "m"), (4.2, 6.6, "p"), (6.6, 7.2, "m"),
                        (10.2, 11.4, "m"), (11.4, 13.2, "p"), (13.2, 15.6, "m"), (15.6, 17.4, "v"), (17.4, 18.6, "m")],
        "fachada_norte": [(0, 0.4, "m"), (0.4, 1.2, "p"), (1.2, 2.3, "m"), (2.3, 3.1, "v"), (3.1, 4.2, "m"),
                          (4.2, 6.6, "p"), (6.6, 7.2, "m"), (10.2, 11.4, "m"), (11.4, 13.2, "v"), (13.2, 14.9, "m"),
                          (14.9, 15.7, "v"), (15.7, 17.0, "m"), (17.0, 17.9, "v"), (17.9, 18.6, "m")],
        "muros_y": {
            0.0: [(0, 8.4, "m")],
            3.6: [(0, 0.3, "m"), (0.3, 5.1, "o"), (5.1, 8.4, "m")],
            7.2: [(0, 2.0, "m"), (2.0, 6.4, "p"), (6.4, 8.4, "m")],
            10.2: [(0, 1.2, "m"), (1.2, 2.2, "p"), (2.2, 3.75, "m"), (3.75, 4.65, "p"), (4.65, 6.0, "m"),
                   (6.0, 7.2, "v"), (7.2, 8.4, "m")],
            14.4: [(0, 3.75, "m"), (3.75, 4.65, "o"), (4.65, 8.4, "m")],
            18.6: [(0, 1.0, "m"), (1.0, 2.6, "v"), (2.6, 8.4, "m")],
        },
        "tabiques": [
            ("x", 5.4, 0.15, 0.5), ("x", 5.4, 1.3, 2.3), ("x", 5.4, 3.0, 3.525),
            ("y", 1.8, 5.45, 8.25),
            ("x", 3.6, 10.35, 12.6), ("x", 3.6, 13.5, 14.325),
            ("x", 4.8, 10.35, 10.8), ("x", 4.8, 11.7, 14.325),
            ("x", 3.6, 14.475, 14.7), ("x", 3.6, 15.6, 16.9), ("x", 3.6, 17.8, 18.45),
            ("y", 16.2, 3.65, 4.75),
            ("x", 4.8, 14.475, 14.8), ("x", 4.8, 15.7, 16.8), ("x", 4.8, 17.6, 18.45),
            ("y", 16.2, 4.85, 8.25),
        ],
        "columnas": [0.0, 3.6, 7.2, 10.2, 14.4, 18.6],
        "espacios": [
            ("COCINA", 0, 0, 3.6, 5.4), ("ROPAS", 0, 5.4, 1.8, 8.4), ("BAÑO", 1.8, 5.4, 3.6, 8.4),
            ("SALA · COMEDOR", 3.6, 0, 7.2, 8.4), ("ZAGUÁN", 7.2, 0, 10.2, 8.4), ("HAB. 3", 10.2, 0, 14.4, 3.6),
            ("HALL", 10.2, 3.6, 16.2, 4.8), ("HAB. 2", 10.2, 4.8, 14.4, 8.4), ("SUITE", 14.4, 0, 18.6, 3.6),
            ("VESTIER", 16.2, 3.6, 18.6, 4.8), ("BAÑO 2", 14.4, 4.8, 16.2, 8.4), ("BAÑO SUITE", 16.2, 4.8, 18.6, 8.4)],
        "muebles": [
            ("Mesón", 0.15, 0.6, 0.75, 4.2, 0.9, "mueble"), ("Isla", 1.6, 1.6, 2.5, 3.8, 0.9, "mueble"),
            ("Comedor", 4.4, 5.0, 5.8, 6.6, 0.75, "madera"), ("Sofá", 4.2, 0.6, 6.6, 1.5, 0.45, "tela"),
            ("Mesa centro", 4.7, 2.0, 6.1, 2.7, 0.4, "madera"), ("Mesa zaguán", 7.9, 2.6, 9.5, 5.6, 0.75, "madera"),
            ("Cama hab 3", 11.6, 0.3, 13.2, 2.3, 0.5, "tela"), ("Cama hab 2", 11.6, 6.2, 13.2, 8.2, 0.5, "tela"),
            ("Cama suite", 15.6, 0.3, 17.4, 2.4, 0.5, "tela")],
    },
}


def construir(op):
    c = OPCIONES[op]
    L = c["L"]
    piezas = []

    def caja(capa, mat, x0, y0, z0, x1, y1, z1, n=""):
        piezas.append({"t": "box", "capa": capa, "mat": mat, "n": n,
                       "a": [round(min(x0, x1), 4), round(min(y0, y1), 4), round(min(z0, z1), 4)],
                       "b": [round(max(x0, x1), 4), round(max(y0, y1), 4), round(max(z0, z1), 4)]})

    def hexa(capa, mat, pts, n=""):
        piezas.append({"t": "hexa", "capa": capa, "mat": mat, "n": n, "p": [[round(v, 4) for v in p] for p in pts]})

    def bloque_y(capa, mat, xa, xb, ya, yb, z0, ztop):
        """Muro a lo largo de y con remate que sigue la cubierta (ztop = función de y), partido en la cumbrera."""
        cortes = [ya] + ([YR] if ya < YR < yb else []) + [yb]
        for y0, y1 in zip(cortes[:-1], cortes[1:]):
            bot = [(xa, y0, z0), (xb, y0, z0), (xb, y1, z0), (xa, y1, z0)]
            top = [(xa, y0, ztop(y0)), (xb, y0, ztop(y0)), (xb, y1, ztop(y1)), (xa, y1, ztop(y1))]
            hexa(capa, mat, bot + top)

    # terreno, sendero y placa de piso
    caja("terreno", "pasto", -14, -14, -0.03, L + 16, 24, 0.0)
    caja("terreno", "grava", L / 2 - 1.2, -12, -0.02, L / 2 + 1.2, -GAL, 0.005, "Sendero")
    caja("piso", "concreto", 0, -GAL, 0.0, L, D, FL - 0.02, "Placa sobre relleno")
    caja("piso", "gres", 0, -GAL, FL - 0.02, L, D, FL, "Piso en gres")

    # muros longitudinales (sur y = 0, norte y = 8.4): remate plano
    for y, tramos in ((0.0, c["fachada_sur"]), (D, c["fachada_norte"])):
        ya, yb = (0, E) if y == 0 else (D - E, D)
        top = zm(y)
        for x0, x1, t in tramos:
            if t == "m":
                caja("muros", "muro", x0, ya, FL, x1, yb, top)
            elif t == "v":
                caja("muros", "muro", x0, ya, FL, x1, yb, FL + VENT[0])
                caja("vidrio", "vidrio", x0, ya + 0.06, FL + VENT[0], x1, ya + 0.09, FL + VENT[1])
                caja("muros", "muro", x0, ya, FL + VENT[1], x1, yb, top)
                caja("carpinteria", "marco", x0, ya + 0.03, FL + VENT[0] - 0.04, x1, ya + 0.12, FL + VENT[0])
            elif t == "p":
                caja("vidrio", "vidrio", x0, ya + 0.06, FL, x1, ya + 0.09, FL + PUERTA)
                caja("muros", "muro", x0, ya, FL + PUERTA, x1, yb, top)
            caja("carpinteria", "marco", x0, ya + 0.03, FL + VENT[1], x1, ya + 0.12, FL + VENT[1] + 0.04) if t in "vp" else None

    # muros a lo largo de y (culatas y portantes interiores): remate inclinado hasta la cubierta
    for x, tramos in c["muros_y"].items():
        if x == 0.0 or any(abs(x - v[0]) < 1e-6 for v in c["volumenes"]):
            xa, xb = x, x + E
        elif any(abs(x - v[1]) < 1e-6 for v in c["volumenes"]):
            xa, xb = x - E, x
        else:
            xa, xb = x - E / 2, x + E / 2
        for y0, y1, t in tramos:
            ya, yb = max(y0, E), min(y1, D - E)
            if yb <= ya:
                continue
            if t == "m":
                bloque_y("muros", "muro", xa, xb, ya, yb, FL, zm)
            elif t == "o":
                bloque_y("muros", "muro", xa, xb, ya, yb, FL + 2.4, zm)
                caja("confinamiento", "concreto", xa - 0.01, ya, FL + 2.4, xb + 0.01, yb, FL + 2.6, "Dintel")
            elif t == "v":
                caja("muros", "muro", xa, ya, FL, xb, yb, FL + VENT[0])
                caja("vidrio", "vidrio", xa + 0.06, ya, FL + VENT[0], xa + 0.09, yb, FL + VENT[1])
                bloque_y("muros", "muro", xa, xb, ya, yb, FL + VENT[1], zm)
            elif t == "p":
                caja("vidrio", "vidrio", xa + 0.06, ya, FL, xa + 0.09, yb, FL + PUERTA)
                bloque_y("muros", "muro", xa, xb, ya, yb, FL + PUERTA, zm)

    # tabiques interiores (no portantes)
    for ax, k, a, b in c["tabiques"]:
        if ax == "x":
            caja("tabiques", "muro_int", a, k - EI / 2, FL, b, k + EI / 2, FL + 2.7)
        else:
            caja("tabiques", "muro_int", k - EI / 2, a, FL, k + EI / 2, b, FL + 2.7)

    # confinamiento: columnetas en esquinas y encuentros, vigas de amarre en el remate
    for x in c["apoyos"]:
        for y in (0.0, D):
            xa = min(max(x - 0.1, 0), L - 0.2)
            ya = 0 if y == 0 else D - E
            caja("confinamiento", "concreto", xa, ya - 0.01, FL, xa + 0.2, ya + E + 0.01, zm(y + (E / 2 if y == 0 else -E / 2)), "Columneta 15x20")
    for y in (0.0, D):
        ya = 0 if y == 0 else D - E
        for x0, x1 in c["volumenes"]:
            caja("confinamiento", "concreto", x0, ya - 0.01, zm(y) - 0.2, x1, ya + E + 0.01, zm(y), "Viga de amarre")
    # viga cinta inclinada sobre culatas y muros portantes
    for x in c["apoyos"]:
        xa = min(max(x - E / 2, 0), L - E)
        for y0, y1 in ((E, YR), (YR, D - E)):
            bot = [(xa - 0.01, y0, zm(y0) - 0.2), (xa + E + 0.01, y0, zm(y0) - 0.2), (xa + E + 0.01, y1, zm(y1) - 0.2), (xa - 0.01, y1, zm(y1) - 0.2)]
            hexa("confinamiento", "concreto", bot + [(p[0], p[1], p[2] + 0.2) for p in bot], "Viga cinta inclinada")

    # galería en madera: columnas, viga de borde y pares cortos
    ygal = -GAL
    for x in c["columnas"]:
        xa = min(max(x - 0.075, 0), L - 0.15)
        caja("galeria", "madera_estr", xa + 0.03, ygal + 0.03, 0.0, xa + 0.12, ygal + 0.12, FL + 0.15, "Pedestal")
        caja("galeria", "madera_estr", xa, ygal, FL + 0.15, xa + 0.15, ygal + 0.15, zm(ygal) - 0.2, "Columna madera 15x15")
        bot = [(xa + 0.03, ygal, zm(ygal) - 0.15), (xa + 0.12, ygal, zm(ygal) - 0.15), (xa + 0.12, 0, zm(0) - 0.15), (xa + 0.03, 0, zm(0) - 0.15)]
        hexa("galeria", "madera_estr", bot + [(p[0], p[1], p[2] + 0.15) for p in bot], "Par de madera")
    caja("galeria", "madera_estr", -0.3, ygal - 0.02, zm(ygal) - 0.2, L + 0.3, ygal + 0.15, zm(ygal), "Viga de borde")

    # correas en C sobre muros, cumbrera y teja
    n = 13
    for i in range(n + 1):
        y = Y_ALERO_S + 0.15 + i * (Y_ALERO_N - Y_ALERO_S - 0.3) / n
        caja("correas", "acero", -ALERO_X, y - 0.035, zr(y) - TEJA - CORREA, L + ALERO_X, y + 0.035, zr(y) - TEJA, "Correa C150")
    for y0, y1 in ((Y_ALERO_S, YR), (YR, Y_ALERO_N)):
        bot = [(-ALERO_X, y0, zr(y0) - TEJA), (L + ALERO_X, y0, zr(y0) - TEJA), (L + ALERO_X, y1, zr(y1) - TEJA), (-ALERO_X, y1, zr(y1) - TEJA)]
        hexa("cubierta", "teja", bot + [(p[0], p[1], p[2] + TEJA) for p in bot], "Teja termoacústica")
    caja("cubierta", "teja_osc", -ALERO_X, YR - 0.18, ZR - 0.02, L + ALERO_X, YR + 0.18, ZR + 0.04, "Caballete")
    # canal norte, bajante y tanque
    caja("cubierta", "galvanizado", -ALERO_X, Y_ALERO_N, zr(Y_ALERO_N) - 0.17, L + ALERO_X, Y_ALERO_N + 0.15, zr(Y_ALERO_N) - 0.03, "Canal")
    caja("cubierta", "galvanizado", L + 0.35, Y_ALERO_N + 0.02, 1.7, L + 0.47, Y_ALERO_N + 0.14, zr(Y_ALERO_N) - 0.17, "Bajante")
    caja("tanque", "tanque", L + 0.2, Y_ALERO_N + 0.25, 0, L + 1.5, Y_ALERO_N + 1.55, 1.7, "Tanque aguas lluvias")

    for nm, x0, y0, x1, y1, h, m in c["muebles"]:
        caja("mobiliario", m, x0, y0, FL, x1, y1, FL + h, nm)
    for (x, y, s) in ((-8.0, 6.0, 3.4), (L + 9.5, -2.5, 2.8), (-4.0, 15.0, 3.8), (L / 2 + 2, 17.0, 3.2), (L + 11, 8.0, 2.6), (-10.0, -5.0, 2.6)):
        caja("arboles", "tronco", x - 0.12, y - 0.12, 0, x + 0.12, y + 0.12, 2.2)
        caja("arboles", "copa", x - s / 2, y - s / 2, 2.0, x + s / 2, y + s / 2, 2.0 + s * 0.85)
    return {"L": L, "piezas": piezas}


if __name__ == "__main__":
    for op in OPCIONES:
        d = construir(op)
        Path(__file__).with_name(f"modelo-{op}.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        print(op, len(d["piezas"]), "piezas")
