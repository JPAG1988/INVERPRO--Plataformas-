"""Lámina de sección constructiva de la Casa Corredor (SVG). Medidas en metros.

Sección por la fachada sur del volumen privado (tramo macizo, x ≈ 14 m), de la galería al interior,
y detalle del canal central de la cubierta mariposa.
Uso: python3 seccion.py -> escribe seccion.svg junto a este archivo.
"""
from pathlib import Path

W_L, H_L = 1500, 1180
ZV, ZB = 3.80, 4.70
def zt(y): return ZV + (ZB - ZV) * abs(y - 4.2) / 6.6
PANEL, CORREA, VIGA = 0.10, 0.15, 0.25
def zbv(y): return zt(y) - PANEL - CORREA - VIGA

out = []
add = out.append

# --------------------------------------------------------------- sección principal
S = 148
OX, OZ = 70 + 2.75 * S, 1010          # origen y = 0, z = 0 en la lámina
def P(y, z): return (OX + y * S, OZ - z * S)
def poly(pts, fill, stroke="#1d2a26", sw=1.0, extra=""):
    add('<polygon points="' + " ".join(f"{P(y,z)[0]:.1f},{P(y,z)[1]:.1f}" for y, z in pts) +
        f'" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
def rect(y0, z0, y1, z1, fill, stroke="#1d2a26", sw=1.0, extra=""):
    poly([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], fill, stroke, sw, extra)
def line(y0, z0, y1, z1, st):
    a, b = P(y0, z0), P(y1, z1)
    add(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" style="{st}"/>')
def perfil_c(yc, z0, h, b=0.06, t=0.008, abre=1):
    """Perfil C cortado: alma vertical y aletas."""
    y0 = yc - b / 2
    pts = [(y0, z0), (y0 + b, z0), (y0 + b, z0 + t), (y0 + t, z0 + t), (y0 + t, z0 + h - t),
           (y0 + b, z0 + h - t), (y0 + b, z0 + h), (y0, z0 + h)]
    if abre < 0:
        pts = [(2 * yc - y, z) for y, z in pts]
    poly(pts, "#2f3436", "#1d2a26", 0.6)

add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_L}" height="{H_L}" viewBox="0 0 {W_L} {H_L}">')
add("""<defs>
<pattern id="tierra" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="10" stroke="#a89a82" stroke-width="1.2"/></pattern>
<pattern id="concreto" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#d9d4ca"/><circle cx="3" cy="4" r="1.1" fill="#8f897d"/><circle cx="10" cy="9" r=".9" fill="#8f897d"/><path d="M7 2 l2 3 -3 0z" fill="none" stroke="#8f897d" stroke-width=".7"/></pattern>
<pattern id="aislante" width="12" height="8" patternUnits="userSpaceOnUse"><rect width="12" height="8" fill="#f3e7b8"/><path d="M0 8 Q3 0 6 8 T12 8" fill="none" stroke="#c9a74a" stroke-width=".8"/></pattern>
<pattern id="madera" width="16" height="6" patternUnits="userSpaceOnUse"><rect width="16" height="6" fill="#c08a58"/><path d="M0 3 Q4 1 8 3 T16 3" fill="none" stroke="#8a5a33" stroke-width=".6"/></pattern>
<pattern id="fibro" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#cfcac0"/><circle cx="3" cy="3" r=".6" fill="#7d776c"/></pattern>
<marker id="pt" markerWidth="6" markerHeight="6" refX="3" refY="3"><circle cx="3" cy="3" r="2.2" fill="#c4502a"/></marker>
</defs>
<style>
 text{font-family:Inter,'DejaVu Sans',sans-serif;fill:#1d2a26}
 .tit{font-size:30px;font-weight:700}
 .sub{font-size:14px;fill:#5c665f}
 .h{font-size:13px;font-weight:700;letter-spacing:.08em}
 .p{font-size:12.5px;fill:#33403b}
 .n{font-size:11px;font-weight:700;fill:#fff;text-anchor:middle}
 .ct{font-size:11px;fill:#5c665f}
 .lv{font-size:11px;fill:#1d2a26;font-weight:600}
</style>""")
add(f'<rect width="{W_L}" height="{H_L}" fill="#f6f3ec"/>')

# terreno y cimentación
rect(-2.75, -0.75, 2.1, 0, "url(#tierra)", "none")
line(-2.75, 0, 2.1, 0, "stroke:#6f6656;stroke-width:1.6")
for yc in (-2.33, 0.0):
    rect(yc - 0.30, -0.70, yc + 0.30, -0.50, "url(#concreto)")      # zapata
    rect(yc - 0.15, -0.50, yc + 0.15, 0.15, "url(#concreto)")       # dado
    rect(yc - 0.12, 0.15, yc + 0.12, 0.165, "#2f3436")              # platina
    for d in (-0.08, 0.08):
        line(yc + d, -0.20, yc + d, 0.19, "stroke:#2f3436;stroke-width:1.6")  # pernos
    perfil_c(yc, 0.165, 0.20, 0.08)                                  # viga de piso C200 (cortada)
# viguetas C100 (en vista, a lo largo de y) y entrepiso
rect(-2.40, 0.365, 2.1, 0.43, "#8e9699", "#1d2a26", 0.7)
rect(-2.40, 0.43, 2.1, 0.447, "url(#fibro)", "#1d2a26", 0.6)        # placa fibrocemento 17 mm
for k in range(int((2.1 + 2.4) / 0.15)):                             # deck en galería (tablas)
    y0 = -2.40 + k * 0.15
    if y0 + 0.14 > -0.0:
        break
    rect(y0, 0.447, y0 + 0.14, 0.47, "url(#madera)", "#6b4a2c", 0.5)
rect(0.15, 0.447, 2.1, 0.462, "#e9e2d4", "#1d2a26", 0.5)             # piso interior (porcelanato)

# muro: fibrocemento + PGC 120 con lana mineral + drywall
rect(0.0, 0.47, 0.012, 3.17, "url(#fibro)", "#1d2a26", 0.7)
rect(0.012, 0.47, 0.132, 3.17, "url(#aislante)", "#1d2a26", 0.7)
rect(0.132, 0.47, 0.145, 3.17, "#f7f6f2", "#1d2a26", 0.7)
rect(0.0, 0.447, 0.145, 0.47, "#2f3436", "#1d2a26", 0.5)             # solera PGU
for zz in (1.2, 2.2):                                                # parales vistos
    line(0.012, zz, 0.132, zz, "stroke:#2f3436;stroke-width:.8;stroke-dasharray:3 2")
rect(-0.01, 3.17, 0.155, 3.25, "#2f3436")                            # viga cinta
# clerestorio: perfil de aluminio y vidrio
rect(0.06, 3.25, 0.09, zbv(0.0) - 0.02, "#bcd6e2", "#5e8fa8", 1.0)
rect(0.04, 3.25, 0.11, 3.28, "#7d868a", "#1d2a26", 0.5)
rect(0.04, zbv(0.0) - 0.05, 0.11, zbv(0.0) - 0.02, "#7d868a", "#1d2a26", 0.5)

# columna de galería (cortada en su eje) y viga de amarre
rect(-2.40, 0.47, -2.25, zbv(-2.33) - 0.20, "#2f3436")
line(-2.385, 0.47, -2.385, zbv(-2.33) - 0.20, "stroke:#7d868a;stroke-width:.6")
rect(-2.40, zbv(-2.33) - 0.20, -2.25, zbv(-2.33), "#2f3436")
rect(-2.39, zbv(-2.33) - 0.19, -2.26, zbv(-2.33) - 0.01, "#f6f3ec", "none")  # tubo hueco

# viga inclinada en vista (pórtico siguiente) y cielo raso
poly([(-2.40, zbv(-2.40)), (2.1, zbv(2.1)), (2.1, zbv(2.1) + VIGA), (-2.40, zbv(-2.40) + VIGA)],
     "#9aa2a5", "#1d2a26", 0.7, 'opacity=".85"')
line(-2.40, zbv(-2.40) + 0.012, 2.1, zbv(2.1) + 0.012, "stroke:#1d2a26;stroke-width:.5")
line(-2.40, zbv(-2.40) + VIGA - 0.012, 2.1, zbv(2.1) + VIGA - 0.012, "stroke:#1d2a26;stroke-width:.5")
poly([(0.145, zbv(0.145) - 0.022), (2.1, zbv(2.1) - 0.022), (2.1, zbv(2.1)), (0.145, zbv(0.145))],
     "url(#madera)", "#6b4a2c", 0.6)

# correas C150 (cortadas) y panel de cubierta
for yc in (-2.35, -1.258, -0.167, 0.925, 2.017):
    if yc > 2.05:
        continue
    perfil_c(yc, zt(yc) - PANEL - CORREA, CORREA, 0.05, 0.006, -1)
poly([(-2.45, zt(-2.45) - PANEL), (2.1, zt(2.1) - PANEL), (2.1, zt(2.1)), (-2.45, zt(-2.45))], "url(#aislante)", "#1d2a26", 0.9)
line(-2.45, zt(-2.45), 2.1, zt(2.1), "stroke:#5b6266;stroke-width:2.2")
line(-2.45, zt(-2.45) - PANEL, 2.1, zt(2.1) - PANEL, "stroke:#5b6266;stroke-width:1.4")
# fascia y gotero
poly([(-2.47, zt(-2.45) - PANEL - CORREA), (-2.43, zt(-2.45) - PANEL - CORREA), (-2.43, zt(-2.45) + 0.02), (-2.47, zt(-2.45) + 0.02)], "#2f3436")
line(-2.47, zt(-2.45) - PANEL - CORREA, -2.50, zt(-2.45) - PANEL - CORREA - 0.04, "stroke:#2f3436;stroke-width:1.6")

# panel corredizo de madera (en vista, detrás del corte) y persona
for k in range(6):
    yv = -2.22 + 0.0
rect(-2.22, 0.47, -2.16, zbv(-2.40) - 0.22, "url(#madera)", "#6b4a2c", 0.6, 'opacity=".9"')
px, pz = P(-1.2, 0.47)
add(f'<g stroke="#1d2a26" stroke-width="1.3" fill="none"><circle cx="{px:.1f}" cy="{pz-1.6*S:.1f}" r="{0.11*S:.1f}"/>'
    f'<line x1="{px:.1f}" y1="{pz-1.49*S:.1f}" x2="{px:.1f}" y2="{pz-0.85*S:.1f}"/>'
    f'<line x1="{px:.1f}" y1="{pz-0.85*S:.1f}" x2="{px-0.13*S:.1f}" y2="{pz:.1f}"/><line x1="{px:.1f}" y1="{pz-0.85*S:.1f}" x2="{px+0.13*S:.1f}" y2="{pz:.1f}"/>'
    f'<line x1="{px-0.22*S:.1f}" y1="{pz-1.3*S:.1f}" x2="{px+0.22*S:.1f}" y2="{pz-1.3*S:.1f}"/></g>')

# niveles
for z, t in ((0.0, "N ±0.00 terreno"), (0.45, "N +0.45 piso"), (3.25, "N +3.25 remate de muro"),
             (round(zbv(0.0), 2), f"N +{zbv(0.0):.2f} clerestorio"), (round(zt(-2.45), 2), f"N +{zt(-2.45):.2f} alero")):
    a = P(2.1, z)
    add(f'<line x1="{a[0]+4:.1f}" y1="{a[1]:.1f}" x2="{a[0]+26:.1f}" y2="{a[1]:.1f}" stroke="#1d2a26" stroke-width=".8"/>')
    add(f'<path d="M{a[0]+26:.1f},{a[1]:.1f} l-5,-6 h10 z" fill="#1d2a26"/>')
    add(f'<text class="lv" x="{a[0]+34:.1f}" y="{a[1]+4:.1f}">{t}</text>')
# cotas
def cota_h(y0, y1, z, txt):
    a, b = P(y0, z), P(y1, z)
    add(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#5c665f" stroke-width=".8"/>')
    for q in (a, b):
        add(f'<line x1="{q[0]-4:.1f}" y1="{q[1]+4:.1f}" x2="{q[0]+4:.1f}" y2="{q[1]-4:.1f}" stroke="#5c665f" stroke-width="1"/>')
    add(f'<text class="ct" text-anchor="middle" x="{(a[0]+b[0])/2:.1f}" y="{a[1]-5:.1f}">{txt}</text>')
cota_h(-2.40, 0.0, -0.82, "galería 2.40")
cota_h(0.0, 0.15, -0.82, "")
add(f'<text class="ct" x="{P(0.2,-0.82)[0]:.1f}" y="{P(0,-0.82)[1]+4:.1f}">muro 0.15</text>')

# llamadas numeradas
llamadas = [
    (1, (-1.6, zt(-1.6) - 0.05), "Panel sándwich termoacústico 100 mm: lámina prepintada y poliuretano"),
    (2, (-1.258, zt(-1.258) - 0.18), "Correa C 150×50×2 mm cada 1.10 m"),
    (3, (-0.6, zbv(-0.6) + 0.12), "Viga inclinada IPE 220 del pórtico (en vista)"),
    (4, (-2.325, zbv(-2.33) - 0.10), "Viga de amarre tubular 200×100×3 mm"),
    (5, (-2.45, zt(-2.45) - 0.08), "Fascia y gotero en lámina galvanizada cal. 22"),
    (6, (-2.325, 2.0), "Columna tubular 150×150×4 mm"),
    (7, (-2.19, 1.4), "Panel corredizo de listones de madera inmunizada"),
    (8, (0.075, 3.55), "Clerestorio: vidrio templado 6 mm en perfil de aluminio"),
    (9, (1.2, zbv(1.2) - 0.012), "Cielo raso en madera machihembrada"),
    (10, (0.07, 3.21), "Viga cinta: remate del muro y apoyo del clerestorio"),
    (11, (0.07, 1.8), "Muro: fibrocemento 12 mm + PGC 120 + lana mineral + drywall 12.7 mm"),
    (12, (1.2, 0.44), "Piso: placa de fibrocemento 17 mm y acabado; deck de madera en galería"),
    (13, (-1.0, 0.40), "Viguetas C 100 cada 1.20 m"),
    (14, (0.0, 0.26), "Viga de piso C 200, sobre la línea de dados"),
    (15, (-2.33, 0.158), "Platina de anclaje 240×240×9 mm con pernos de 1/2\""),
    (16, (0.0, -0.3), "Dado de concreto 30×30 y zapata 60×60"),
]
pos_globo = {1: (-2.2, 5.15), 2: (-1.25, 5.05), 3: (-0.2, 5.0), 4: (-2.68, 4.05), 5: (-2.68, 4.75),
             6: (-2.68, 2.6), 7: (-2.68, 1.8), 8: (0.75, 3.95), 9: (1.55, 3.55), 10: (0.75, 2.95),
             11: (0.75, 2.2), 12: (1.55, 0.95), 13: (-1.6, 1.0), 14: (0.75, -0.25), 15: (-1.6, -0.35),
             16: (0.75, -0.55)}
for n, (ya, za), _ in llamadas:
    a = P(ya, za); g = P(*pos_globo[n])
    add(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{g[0]:.1f}" y2="{g[1]:.1f}" stroke="#c4502a" stroke-width=".9"/>')
    add(f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="2.6" fill="#c4502a"/>')
    add(f'<circle cx="{g[0]:.1f}" cy="{g[1]:.1f}" r="10" fill="#c4502a"/><text class="n" x="{g[0]:.1f}" y="{g[1]+4:.1f}">{n}</text>')

# --------------------------------------------------------------- columna derecha: leyenda
cx0, y = 995, 150
add(f'<text class="h" x="{cx0}" y="{y}">COMPONENTES</text>'); y += 24
for n, _, t in llamadas:
    add(f'<circle cx="{cx0+9}" cy="{y-4}" r="9" fill="#c4502a"/><text class="n" x="{cx0+9}" y="{y}">{n}</text>')
    add(f'<text class="p" x="{cx0+26}" y="{y}">{t}</text>')
    y += 23

# --------------------------------------------------------------- detalle canal central
S2 = 190
DX, DZ = 995 + 1.0 * S2, 1010 + 3.30 * S2 - 70
def Q(y, z): return (DX + (y - 4.2) * S2, DZ - (z - 3.30) * S2 - 0)
y += 18
add(f'<text class="h" x="{cx0}" y="{y}">DETALLE · CANAL CENTRAL DE LA CUBIERTA MARIPOSA</text>')
DZ = y + 40 + (ZV + 0.05 - 3.30) * S2
def Q(yy, zz): return (DX + (yy - 4.2) * S2, DZ - (zz - 3.30) * S2)
def qpoly(pts, fill, stroke="#1d2a26", sw=1.0):
    add('<polygon points="' + " ".join(f"{Q(a,b)[0]:.1f},{Q(a,b)[1]:.1f}" for a, b in pts) + f'" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
for s_ in (-1, 1):
    y1 = 4.2 + s_ * 1.2
    yi = 4.2 + s_ * 0.25
    qpoly([(yi, zt(yi) - PANEL), (y1, zt(y1) - PANEL), (y1, zt(y1)), (yi, zt(yi))], "url(#aislante)")
    qpoly([(4.2 + s_ * 0.02, zbv(4.2)), (y1, zbv(y1)), (y1, zbv(y1) + VIGA), (4.2 + s_ * 0.02, zbv(4.2) + VIGA)], "#9aa2a5", "#1d2a26", 0.7)
    yc = 4.2 + s_ * 0.55
    a = Q(yc, zt(yc) - PANEL - CORREA)
    add(f'<rect x="{a[0]-4.5:.1f}" y="{a[1]-CORREA*S2:.1f}" width="9" height="{CORREA*S2:.1f}" fill="#2f3436"/>')
# canal en lámina galvanizada y platina de unión
qpoly([(3.95, ZV + 0.01), (4.0, ZV - 0.15), (4.4, ZV - 0.15), (4.45, ZV + 0.01), (4.43, ZV + 0.01), (4.385, ZV - 0.135),
       (4.015, ZV - 0.135), (3.97, ZV + 0.01)], "#aeb5b8", "#1d2a26", 0.8)
a = Q(4.2, zbv(4.2) + VIGA)
add(f'<rect x="{a[0]-5:.1f}" y="{a[1]:.1f}" width="10" height="{VIGA*S2:.1f}" fill="#2f3436"/>')
b = Q(4.2, ZV - 0.07)
add(f'<path d="M{b[0]-18:.1f},{b[1]:.1f} q18,-8 36,0" fill="none" stroke="#5e8fa8" stroke-width="2"/>')
notas_canal = [((3.4, zt(3.4) - 0.05), "Panel sándwich con traslapo y sello sobre el canal"),
               ((4.2, ZV - 0.05), "Canal en lámina galvanizada cal. 20, pendiente 1% hacia el tanque"),
               ((4.75, zt(4.75) - 0.18), "Correa C 150 a 0.55 m del eje del canal"),
               ((4.2, zbv(4.2) + 0.12), "Platina de unión de las dos vigas IPE 220")]
yb = Q(4.2, zbv(5.4) - 0.1)[1] + 26
for k, ((ya, za), t) in enumerate(notas_canal):
    letra = "ABCD"[k]
    a = Q(ya, za)
    add(f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="8" fill="#5e8fa8"/><text class="n" x="{a[0]:.1f}" y="{a[1]+3.5:.1f}">{letra}</text>')
    add(f'<circle cx="{cx0+9}" cy="{yb+k*21-4}" r="8" fill="#5e8fa8"/><text class="n" x="{cx0+9}" y="{yb+k*21-0.5}">{letra}</text>')
    add(f'<text class="p" x="{cx0+26}" y="{yb+k*21}">{t}</text>')

# --------------------------------------------------------------- ventajas del sistema
yv = 840
add(f'<text class="h" x="{cx0}" y="{yv}">POR QUÉ ESTE SISTEMA</text>')
for k, t in enumerate(["• Construcción en seco: se arma en semanas, con poca agua y poco escombro.",
                       "• Liviano: dados pequeños en lugar de placa de cimentación.",
                       "• Piso elevado: protege de la humedad y ventila por debajo.",
                       "• Muros con lana mineral y cubierta aislada: interior más fresco.",
                       "• Módulo de 1.20 m: aprovecha las láminas sin desperdicio."]):
    add(f'<text class="p" x="{cx0}" y="{yv + 24 + k*20}">{t}</text>')

# --------------------------------------------------------------- encabezado y pie
add('<text class="tit" x="60" y="62">CASA CORREDOR · SECCIÓN CONSTRUCTIVA</text>')
add('<text class="sub" x="62" y="88">Por la fachada sur del volumen privado, de la galería al interior · Estructura metálica y construcción liviana en seco</text>')
add(f'<text class="sub" x="60" y="{H_L-14}" style="font-size:11.5px">Bosquejo de anteproyecto. Perfiles y espesores indicativos: los define el diseño estructural (NSR-10) firmado por un ingeniero matriculado. Dibujo sin escala exacta.</text>')
add('</svg>')
Path(__file__).with_name("seccion.svg").write_text("\n".join(out), encoding="utf-8")
print("ok")
