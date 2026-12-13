"""Sección constructiva común a las dos opciones de la Casa Llanera + comparativo (SVG). Medidas en metros.

Uso: python3 seccion.py -> seccion.svg
"""
from pathlib import Path

from modelo import D, FL, GAL, YR, ZR, TEJA, CORREA, E, Y_ALERO_S, Y_ALERO_N, zr, zm
from planta import lamina

S = 75
ANCHO, ALTO = 1500, 1040
OX, BZ = 60, 610              # y = Y_ALERO_S - 0.3 en OX; z = 0 en BZ
def CX(y): return OX + (y - Y_ALERO_S + 1.3) * S
def CZ(z): return BZ - z * S

out = []
add = out.append
def poly(pts, st): add(f'<polygon points="{" ".join(f"{CX(a):.1f},{CZ(b):.1f}" for a, b in pts)}" style="{st}"/>')
def caja(y0, z0, y1, z1, st): poly([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], st)
def ln(y0, z0, y1, z1, st): add(f'<line x1="{CX(y0):.1f}" y1="{CZ(z0):.1f}" x2="{CX(y1):.1f}" y2="{CZ(z1):.1f}" style="{st}"/>')

add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{ANCHO}" height="{ALTO}" viewBox="0 0 {ANCHO} {ALTO}">')
add("""<defs>
 <pattern id="tierra" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M0,10 L10,0" stroke="#a89c86" stroke-width="1"/></pattern>
 <pattern id="ciclo" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#b9b2a4"/><circle cx="4" cy="5" r="2.4" fill="#8f877a"/><circle cx="10" cy="11" r="2" fill="#8f877a"/></pattern>
 <pattern id="bloque" width="12" height="16" patternUnits="userSpaceOnUse"><rect width="12" height="16" fill="#d9d2c4"/><path d="M0,15.5 L12,15.5" stroke="#a89c86" stroke-width="1"/></pattern>
 <pattern id="relleno" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#e3d8c2"/><circle cx="2" cy="2" r="1" fill="#b4a685"/><circle cx="6" cy="6" r="1" fill="#b4a685"/></pattern>
</defs>
<style>
 text{font-family:Inter,'DejaVu Sans',sans-serif;fill:#1d2a26;white-space:pre}
 .tit{font-size:30px;font-weight:700}
 .sub{font-size:14px;fill:#5c665f}
 .h{font-size:13px;font-weight:700;letter-spacing:.08em}
 .p{font-size:12.5px;fill:#33403b}
 .n{font-size:11px;font-weight:700;fill:#fff;text-anchor:middle}
 .ct{font-size:11px;fill:#5c665f}
</style>""")
add(f'<rect width="{ANCHO}" height="{ALTO}" fill="#f6f3ec"/>')

CONC = "fill:#b9b4aa;stroke:#1d2a26;stroke-width:1"
MAD = "fill:#9a6a40;stroke:#1d2a26;stroke-width:1"
LIN = "stroke:#1d2a26;stroke-width:1"

# terreno
caja(Y_ALERO_S - 0.3, -0.75, Y_ALERO_N + 1.0, 0, "fill:url(#tierra);stroke:none")
ln(Y_ALERO_S - 0.3, 0, Y_ALERO_N + 1.0, 0, "stroke:#8a7f6c;stroke-width:1.6")

# muro portante de fondo en alzado (culata)
poly([(E, FL), (E, zm(E)), (YR, zm(YR)), (D - E, zm(D - E)), (D - E, FL)], "fill:#efe9dd;stroke:#b5ab98;stroke-width:1")
for y0, y1 in ((E, YR), (YR, D - E)):   # viga cinta inclinada (en alzado)
    poly([(y0, zm(y0) - 0.2), (y1, zm(y1) - 0.2), (y1, zm(y1)), (y0, zm(y0))], "fill:#d6d1c6;stroke:#b5ab98;stroke-width:1")
ln(3.0, FL, 3.0, zm(3.0) - 0.2, "stroke:#b5ab98;stroke-width:1;stroke-dasharray:4 3")

# relleno, placa y piso
caja(-GAL, 0, D, FL - 0.10, "fill:url(#relleno);stroke:none")
caja(-GAL, FL - 0.10, D, FL - 0.02, CONC)
caja(-GAL, FL - 0.02, D, FL, "fill:#b8673f;stroke:#1d2a26;stroke-width:.8")
# cimiento corrido + viga de cimentación bajo muros y borde de galería
for yc in (E / 2, D - E / 2, -GAL + 0.1):
    caja(yc - 0.2, -0.60, yc + 0.2, -0.20, "fill:url(#ciclo);stroke:#1d2a26;stroke-width:1")
    caja(yc - 0.1, -0.20, yc + 0.1, FL - 0.10, CONC)

# muros cortados (sur y norte) con ventana
for y0 in (0.0, D - E):
    y1 = y0 + E
    caja(y0, FL, y1, FL + 1.0, "fill:url(#bloque);stroke:#1d2a26;stroke-width:1.2")
    caja(y0, FL + 2.3, y1, FL + 2.45, CONC)                          # dintel
    caja(y0, FL + 2.45, y1, zm(y0 + E / 2) - 0.2, "fill:url(#bloque);stroke:#1d2a26;stroke-width:1.2")
    caja(y0, zm(y0 + E / 2) - 0.2, y1, zm(y0 + E / 2), CONC)         # viga de amarre
    caja(y0 + 0.05, FL + 1.0, y0 + 0.10, FL + 2.3, "fill:#9cc3d6;stroke:#5e8fa8;stroke-width:1")
    for yy in (y0 - 0.015, y1):                                     # pañete
        ln(yy + 0.0075, FL, yy + 0.0075, zm(y0 + E / 2), "stroke:#1d2a26;stroke-width:.6")

# galería: pedestal, columna, viga de borde, par
caja(-GAL, FL, -GAL + 0.2, FL + 0.15, CONC)
caja(-GAL + 0.025, FL + 0.15, -GAL + 0.175, zm(-GAL) - 0.2, MAD)
caja(-GAL, zm(-GAL) - 0.2, -GAL + 0.2, zm(-GAL), "fill:#7a5232;stroke:#1d2a26;stroke-width:1")
poly([(-GAL, zm(-GAL) - 0.15), (0, zm(0) - 0.15), (0, zm(0)), (-GAL, zm(-GAL))], MAD)

# correas y teja
n = 13
for i in range(n + 1):
    y = Y_ALERO_S + 0.15 + i * (Y_ALERO_N - Y_ALERO_S - 0.3) / n
    zt = zr(y) - TEJA
    add(f'<path d="M{CX(y)+3:.1f},{CZ(zt):.1f} h-6 v{CORREA*S:.1f} h6" fill="none" stroke="#1d2a26" stroke-width="2"/>')
tope = [(y, zr(y)) for y in (Y_ALERO_S, YR, Y_ALERO_N)]
base = [(y, zr(y) - TEJA) for y in (Y_ALERO_N, YR, Y_ALERO_S)]
poly(tope + base, "fill:#a9532f;stroke:#1d2a26;stroke-width:1")
poly([(YR - 0.2, ZR - 0.05), (YR, ZR + 0.06), (YR + 0.2, ZR - 0.05)], "fill:#7d3a22;stroke:#1d2a26;stroke-width:1")
# canal y bajante
yc_ = Y_ALERO_N
add(f'<path d="M{CX(yc_-0.05):.1f},{CZ(zr(yc_)-0.04):.1f} v12 q0,6 6,6 h10 q6,0 6,-6 v-16" fill="#aeb5b8" stroke="#1d2a26" stroke-width="1.2"/>')
ln(yc_ + 0.12, zr(yc_) - 0.30, yc_ + 0.12, 0.05, "stroke:#7c8588;stroke-width:5")
# andén
caja(D, -0.02, D + 0.8, 0.08, CONC)

# lluvia
add('<defs><marker id="fl" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="#5e8fa8"/></marker></defs>')
add(f'<path d="M{CX(D+1.3):.1f},{CZ(2.0):.1f} L{CX(D+1.3):.1f},{CZ(0.6):.1f}" stroke="#5e8fa8" stroke-width="1.4" stroke-dasharray="5 4" marker-end="url(#fl)"/>')
add(f'<text class="ct" x="{CX(D+1.4):.1f}" y="{CZ(1.3):.1f}">al tanque</text>')

# persona
px, pz = CX(4.6), CZ(FL)
add(f'<g stroke="#1d2a26" stroke-width="1.3" fill="none"><circle cx="{px:.1f}" cy="{pz-1.6*S:.1f}" r="7"/>'
    f'<line x1="{px:.1f}" y1="{pz-1.48*S:.1f}" x2="{px:.1f}" y2="{pz-0.85*S:.1f}"/>'
    f'<line x1="{px:.1f}" y1="{pz-0.85*S:.1f}" x2="{px-9:.1f}" y2="{pz:.1f}"/><line x1="{px:.1f}" y1="{pz-0.85*S:.1f}" x2="{px+9:.1f}" y2="{pz:.1f}"/>'
    f'<line x1="{px-12:.1f}" y1="{pz-1.25*S:.1f}" x2="{px+12:.1f}" y2="{pz-1.25*S:.1f}"/></g>')

# niveles
for z, t in ((0, "±0.00 terreno"), (FL, f"+{FL:.2f} piso"), (FL + 2.3, f"+{FL+2.3:.2f} dintel"),
             (zm(0), f"+{zm(0):.2f}"), (zm(D), f"+{zm(D):.2f}"), (ZR, f"+{ZR:.2f} cumbrera")):
    ln(Y_ALERO_S - 1.3, z, Y_ALERO_S - 0.4, z, "stroke:#5c665f;stroke-width:.8")
    add(f'<text class="ct" x="{CX(Y_ALERO_S-1.3):.1f}" y="{CZ(z)-4:.1f}">{t}</text>')
add(f'<text class="ct" x="{CX(-GAL/2)-40:.1f}" y="{CZ(-0.95):.1f}">galería {GAL:.2f}</text>')
add(f'<text class="ct" x="{CX(D/2)-40:.1f}" y="{CZ(-0.95):.1f}">interior {D:.2f}</text>')

# llamados
LL = [  # (n, ancla y,z, posición del círculo y,z, texto)
    (1, (1.6, zr(1.6) - 0.02), (1.4, 5.15), "Teja termoacústica a dos aguas, pendiente 25 %"),
    (2, (5.8, zr(5.8) - 0.12), (6.2, 4.85), "Correa C 150×50×2 mm cada 0.90 m (única pieza de acero)"),
    (3, (YR, ZR + 0.03), (YR - 0.6, 5.0), "Caballete en teja"),
    (4, (6.8, zm(6.8) - 0.1), (7.3, 3.9), "Viga cinta inclinada 15×20 sobre culatas y muros portantes"),
    (5, (D - 0.07, zm(D) - 0.1), (D + 0.55, 3.5), "Viga de amarre 15×20 (4 Ø 3/8\", estribos Ø 1/4\" c/15)"),
    (6, (D - 0.07, 0.95), (D + 0.65, 1.6), "Muro en bloque de 15 cm con pañete y pintura"),
    (7, (3.0, 2.2), (2.2, 2.7), "Columneta 15×20 en esquinas y encuentros (NSR-10, tít. E)"),
    (8, (0.07, 2.2), (0.75, 2.25), "Ventana en aluminio y vidrio; dintel en concreto"),
    (9, (2.0, FL - 0.01), (2.0, 0.9), "Piso en gres sobre placa de 8 cm con malla electrosoldada"),
    (10, (3.6, 0.15), (3.6, -0.45), "Relleno en recebo compactado por capas"),
    (11, (D - 0.07, -0.4), (D + 0.75, -0.5), "Viga de cimentación 20×25 sobre cimiento ciclópeo 40×40"),
    (12, (-GAL + 0.1, 1.6), (-GAL + 0.75, 1.6), "Columna de madera inmunizada 15×15 sobre pedestal y platina"),
    (13, (-1.2, zm(-1.2) - 0.08), (-1.4, 2.35), "Viga de borde y pares de madera; libre 2.40 m"),
    (14, (Y_ALERO_N + 0.05, zr(Y_ALERO_N) - 0.12), (Y_ALERO_N + 0.6, 3.1), "Canal en lámina galvanizada y bajante de 3\" al tanque"),
    (15, (D + 0.4, 0.06), (D + 0.4, 0.6), "Andén perimetral: aleja el agua de los muros"),
]
for k, (ya, za), (yb, zb), _ in LL:
    add(f'<line x1="{CX(ya):.1f}" y1="{CZ(za):.1f}" x2="{CX(yb):.1f}" y2="{CZ(zb):.1f}" stroke="#c4502a" stroke-width="1"/>')
    add(f'<circle cx="{CX(ya):.1f}" cy="{CZ(za):.1f}" r="2.6" fill="#c4502a"/>')
    add(f'<circle cx="{CX(yb):.1f}" cy="{CZ(zb):.1f}" r="10" fill="#c4502a"/><text class="n" x="{CX(yb):.1f}" y="{CZ(zb)+4:.1f}">{k}</text>')

cx0 = 1150
y = 140
add(f'<text class="h" x="{cx0}" y="{y}">COMPONENTES</text>'); y += 22
for k, _, _, t in LL:
    palabras, linea, lineas = t.split(), "", []
    for w in palabras:
        if len(linea) + len(w) > 40:
            lineas.append(linea); linea = w
        else:
            linea = (linea + " " + w).strip()
    lineas.append(linea)
    add(f'<circle cx="{cx0+9}" cy="{y-4}" r="9" fill="#c4502a"/><text class="n" x="{cx0+9}" y="{y}">{k}</text>')
    for j, l in enumerate(lineas):
        add(f'<text class="p" x="{cx0+26}" y="{y + j*16}">{l}</text>')
    y += 16 * len(lineas) + 8

add('<text class="tit" x="60" y="62">CASA LLANERA · SECCIÓN CONSTRUCTIVA</text>')
add('<text class="sub" x="62" y="90">Sistema común a las opciones 1 y 2 · mampostería confinada, cubierta liviana en teja, galería en madera · escala gráfica 1:50 aprox.</text>')

# ---------------------------------------------------------------- comparativo
r1, r2 = lamina("op1"), lamina("op2")
ty = 735
add(f'<text class="h" x="60" y="{ty}">COMPARATIVO DE LAS DOS OPCIONES</text>')
cols = [60, 420, 560, 700]
add(f'<text class="p" style="font-weight:700" x="{cols[1]}" y="{ty+28}">Opción 1</text><text class="p" style="font-weight:700" x="{cols[2]}" y="{ty+28}">Opción 2</text><text class="p" style="font-weight:700" x="{cols[3]}" y="{ty+28}">Diferencia</text>')
filas = [("Área cerrada (m²)", r1["cerrada"], r2["cerrada"]),
         ("Zaguán cubierto (m²)", r1["zaguan"], r2["zaguan"]),
         ("Galería sur (m²)", r1["galeria"], r2["galeria"]),
         ("Cubierta en pendiente (m²)", r1["cubierta"], r2["cubierta"]),
         ("Muro exterior (m lineales)", r1["perimetro"], r2["perimetro"]),
         ("Acero en correas (t)", r1["acero_t"], r2["acero_t"]),
         ("Costo estimado ($ M)", r1["cerrada"] * 2 + (r1["galeria"] + r1["zaguan"]), r2["cerrada"] * 2 + (r2["galeria"] + r2["zaguan"]))]
yy = ty + 50
for nm, a, b in filas:
    fmt = "{:.1f}" if "t)" in nm else "{:.0f}"
    dif = b - a
    add(f'<text class="p" x="{cols[0]}" y="{yy}">{nm}</text><text class="p" x="{cols[1]}" y="{yy}">{fmt.format(a)}</text>'
        f'<text class="p" x="{cols[2]}" y="{yy}">{fmt.format(b)}</text><text class="p" x="{cols[3]}" y="{yy}">{("+" + fmt.format(dif)) if abs(dif) > 0.05 else "igual"}</text>')
    add(f'<line x1="60" y1="{yy+7}" x2="800" y2="{yy+7}" stroke="#d8d0c2" stroke-width=".8"/>')
    yy += 24
add(f'<text class="ct" x="60" y="{yy+6}">Costo: cerrado a $2.000.000/m² y áreas cubiertas abiertas a ~$1.000.000/m². Cifras de referencia por validar con un maestro de obra local.</text>')

nx = 860
add(f'<text class="h" x="{nx}" y="{ty}">POR QUÉ ES FÁCIL Y ECONÓMICO</text>')
for k, t in enumerate(["• De ~9 t de acero (Casa Corredor) a ~1.2 t: solo correas.",
                       "• Una sola cubierta a dos aguas, sin canales internos.",
                       "• Muros que cargan: no hay pórticos, soldadura ni grúa.",
                       "• Bloque, concreto y madera: oficios que domina",
                       "   cualquier cuadrilla de Yopal; insumos en la ciudad.",
                       "• Plomería agrupada en una franja de servicios.",
                       "• Módulo de 3.60 m: dimensiones repetidas, menos",
                       "   cortes y desperdicio.",
                       "• Diseño estructural y planos para licencia:",
                       "   profesional matriculado (NSR-10)."]):
    add(f'<text class="p" x="{nx}" y="{ty + 28 + k*19}">{t}</text>')

# escala gráfica 1 m
sx, sy = 60, ALTO - 50
for k in range(3):
    add(f'<rect x="{sx + k*S}" y="{sy}" width="{S}" height="6" fill="{"#1d2a26" if k % 2 == 0 else "#f6f3ec"}" stroke="#1d2a26" stroke-width=".8"/>')
add(f'<text class="ct" x="{sx}" y="{sy+20}">0</text><text class="ct" x="{sx+3*S-10}" y="{sy+20}">3 m</text>')
add(f'<text class="sub" x="330" y="{sy+12}" style="font-size:11.5px">Bosquejo conceptual sin valor para licencia: dimensiones y refuerzos indicativos; los define el diseño estructural.</text>')
add('</svg>')
Path(__file__).with_name("seccion.svg").write_text("\n".join(out), encoding="utf-8")
print("ok")
