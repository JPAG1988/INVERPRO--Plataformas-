"""Láminas de planta de la Casa Llanera, opciones 1 y 2 (SVG). Medidas en metros.

Usa la misma geometría que modelo.py (OPCIONES). Uso: python3 planta.py -> planta-op1.svg y planta-op2.svg.
"""
from math import hypot
from pathlib import Path

from modelo import (OPCIONES, D, FL, GAL, YR, PEND, ZR, TEJA, CORREA, E, PUERTA, VENT,
                    Y_ALERO_S, Y_ALERO_N, ALERO_X, zr, zm)

S = 48
OX, OY = 60, 132
ANCHO, ALTO = 1500, 1180
KG_M_CORREA = 4.6        # C 150×50×15×2 mm, aprox.
N_CORREAS = 14

TEXTOS = {
    "op1": {
        "sub": "Casa campestre de un piso en mampostería confinada · 131 m² · un solo volumen bajo cubierta a dos aguas",
        "concepto": ["Un rectángulo de 8.40 × 15.60 m bajo una cubierta",
                     "a dos aguas, con una galería de 2.40 m al sur: la",
                     "casa llanera de siempre, hecha con lo que sabe",
                     "hacer cualquier maestro de Yopal. Muros de",
                     "bloque que cargan el techo, una sola altura de",
                     "cubierta y ningún pórtico metálico."],
        "claves": ["• Hab. 3 con puerta propia a la galería: huésped",
                   "   o arriendo independiente.",
                   "• Cocina y servicios al occidente: frenan el sol",
                   "   de la tarde y agrupan la plomería.",
                   "• Sala-comedor de 4.80 m, abierta a galería y",
                   "   al patio norte: ventilación cruzada.",
                   "• Suite con vestier de paso y baño propio."],
    },
    "op2": {
        "sub": "Casa campestre de un piso en mampostería confinada · 131 m² + zaguán · dos alas bajo una sola cubierta",
        "concepto": ["Las mismas áreas de la opción 1, separadas en",
                     "dos alas por un zaguán abierto de 3.00 m: el",
                     "paso cubierto de la casa de hato. El zaguán es",
                     "comedor exterior, sombra y corriente de aire.",
                     "Se gana en carácter y en independencia de las",
                     "habitaciones; cuesta más muro y más cubierta."],
        "claves": ["• Zaguán: comedor al aire libre y entrada.",
                   "• Hab. 3 abre al zaguán: se arrienda aparte",
                   "   sin pasar por la zona social.",
                   "• Las habitaciones quedan separadas del ruido",
                   "   de la sala y la cocina.",
                   "• Cocina y servicios al occidente, plomería",
                   "   agrupada."],
    },
}


def lamina(op):
    c = OPCIONES[op]
    L = c["L"]
    T = TEXTOS[op]
    out = []
    add = out.append

    def X(x): return OX + (x + ALERO_X) * S
    def Y(y): return OY + (Y_ALERO_N - y) * S

    def rect(x0, y0, x1, y1, cls):
        add(f'<rect class="{cls}" x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{(x1-x0)*S:.1f}" height="{(y1-y0)*S:.1f}"/>')

    def line(x0, y0, x1, y1, cls):
        add(f'<line class="{cls}" x1="{X(x0):.1f}" y1="{Y(y0):.1f}" x2="{X(x1):.1f}" y2="{Y(y1):.1f}"/>')

    def text(x, y, s, cls="t", dy=0):
        add(f'<text class="{cls}" x="{X(x):.1f}" y="{Y(y)+dy:.1f}">{s}</text>')

    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{ANCHO}" height="{ALTO}" viewBox="0 0 {ANCHO} {ALTO}">')
    add("""<style>
 text{font-family:Inter,'DejaVu Sans',sans-serif;fill:#1d2a26;white-space:pre}
 .fondo{fill:#f6f3ec}
 .gal{fill:#ead2bf;stroke:none}
 .vol{fill:#ffffff;stroke:none}
 .zag{fill:#f0dccb;stroke:none}
 .cub{fill:none;stroke:#8a7f6c;stroke-width:1.2;stroke-dasharray:8 5}
 .cumb{stroke:#a9532f;stroke-width:1.2;stroke-dasharray:14 4 3 4}
 .m{stroke:#1d2a26;stroke-width:7.2;stroke-linecap:square}
 .v{stroke:#5e8fa8;stroke-width:2.2}
 .i{stroke:#1d2a26;stroke-width:4.4;stroke-linecap:butt}
 .col{fill:#7a5232}
 .mob{fill:none;stroke:#9a9384;stroke-width:1.1}
 .rn{font-size:12.5px;font-weight:600;text-anchor:middle;letter-spacing:.02em}
 .ra{font-size:11px;text-anchor:middle;fill:#5c665f}
 .cota{stroke:#5c665f;stroke-width:.9}
 .ct{font-size:11px;fill:#5c665f;text-anchor:middle}
 .tit{font-size:30px;font-weight:700;letter-spacing:.01em}
 .sub{font-size:14px;fill:#5c665f}
 .h{font-size:13px;font-weight:700;letter-spacing:.08em}
 .p{font-size:12.5px;fill:#33403b}
 .zona{font-size:11px;fill:#8a5a3a;text-anchor:middle;letter-spacing:.12em;font-weight:600}
</style>""")
    add(f'<rect class="fondo" width="{ANCHO}" height="{ALTO}"/>')

    # pisos
    rect(0, -GAL, L, 0, "gal")
    for x0, x1 in c["volumenes"]:
        rect(x0, 0, x1, D, "vol")
    if len(c["volumenes"]) > 1:
        rect(c["volumenes"][0][1], 0, c["volumenes"][1][0], D, "zag")
    rect(-ALERO_X, Y_ALERO_S, L + ALERO_X, Y_ALERO_N, "cub")
    line(-ALERO_X, YR, L + ALERO_X, YR, "cumb")

    for nm, x0, y0, x1, y1, h, m in c["muebles"]:
        rect(x0, y0, x1, y1, "mob")

    # muros exteriores longitudinales
    def vano(x0, y0, x1, y1, t):
        if t == "m":
            line(x0, y0, x1, y1, "m")
        elif t in "vp":
            d = 0.05
            if y0 == y1:
                line(x0, y0 - d, x1, y1 - d, "v"); line(x0, y0 + d, x1, y1 + d, "v")
                if t == "p":
                    line(x0, y0 - 0.07, x0, y0 + 0.07, "v"); line(x1, y0 - 0.07, x1, y0 + 0.07, "v")
            else:
                line(x0 - d, y0, x1 - d, y1, "v"); line(x0 + d, y0, x1 + d, y1, "v")
    for y, tramos in ((E / 2, c["fachada_sur"]), (D - E / 2, c["fachada_norte"])):
        for x0, x1, t in tramos:
            vano(x0, y, x1, y, t)
    for x, tramos in c["muros_y"].items():
        if x == 0.0 or any(abs(x - v[0]) < 1e-6 for v in c["volumenes"]):
            xm = x + E / 2
        elif any(abs(x - v[1]) < 1e-6 for v in c["volumenes"]):
            xm = x - E / 2
        else:
            xm = x
        for y0, y1, t in tramos:
            vano(xm, max(y0, 0.0), xm, min(y1, D), t)
    for ax, k, a, b in c["tabiques"]:
        if ax == "x":
            line(a, k, b, k, "i")
        else:
            line(k, a, k, b, "i")
    for x in c["columnas"]:
        xa = min(max(x - 0.075, 0), L - 0.15)
        rect(xa, -GAL, xa + 0.15, -GAL + 0.15, "col")

    # rótulos
    areas = {}
    for nm, x0, y0, x1, y1 in c["espacios"]:
        a = (x1 - x0) * (y1 - y0)
        areas[nm] = a
        xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
        if nm in ("HALL", "VESTIER"):
            text(xc, yc, nm, "ra", 4)
            continue
        if nm == "ZAGUÁN":
            yc = 7.3
        if nm == "SALA · COMEDOR":
            yc = 3.6
        if nm.startswith("HAB") or nm == "SUITE":
            yc = yc + (0.15 if y0 == 0 else 0.1)
            if y0 == 0:
                yc = 2.9
            else:
                yc = 5.6
        if nm == "COCINA":
            yc = 4.6
        text(xc, yc, nm, "rn", -3)
        text(xc, yc, f"{a:.1f} m²", "ra", 12)
    text(L / 2, -1.35, f"GALERÍA SUR · {L*GAL:.1f} m² · PISO EN GRES", "zona")
    text(L / 2, Y_ALERO_N - 0.25, "ALERO NORTE · CANAL A TANQUE DE AGUAS LLUVIAS", "zona")

    # cotas
    def cota_h(x0, x1, y, txt):
        line(x0, y, x1, y, "cota"); line(x0, y - 0.15, x0, y + 0.15, "cota"); line(x1, y - 0.15, x1, y + 0.15, "cota")
        add(f'<text class="ct" x="{(X(x0)+X(x1))/2:.1f}" y="{Y(y)-5:.1f}">{txt}</text>')

    def cota_v(x, y0, y1, txt):
        line(x, y0, x, y1, "cota"); line(x - 0.15, y0, x + 0.15, y0, "cota"); line(x - 0.15, y1, x + 0.15, y1, "cota")
        add(f'<text class="ct" transform="rotate(-90 {X(x)-6:.1f} {(Y(y0)+Y(y1))/2:.1f})" x="{X(x)-6:.1f}" y="{(Y(y0)+Y(y1))/2:.1f}">{txt}</text>')

    yb = Y_ALERO_S - 0.45
    ap = c["apoyos"]
    for a, b in zip(ap[:-1], ap[1:]):
        cota_h(a, b, yb, f"{b-a:.2f}")
    cota_h(0, L, yb - 0.7, f"{L:.2f}")
    xv = L + ALERO_X + 0.45
    cota_v(xv, 0, D, f"{D:.2f}"); cota_v(xv, -GAL, 0, f"{GAL:.2f}")

    # norte
    add(f'<g transform="translate(1420,1092)"><circle r="17" fill="none" stroke="#1d2a26" stroke-width="1.2"/>'
        '<path d="M0,-14 L6,8 L0,4 L-6,8 Z" fill="#1d2a26"/><text y="-21" class="ct" style="font-weight:700;fill:#1d2a26">N</text></g>')

    # marca del corte A-A en planta
    xa_ = 6.0 if op == "op1" else 5.4
    add(f'<text class="h" x="{X(xa_):.1f}" y="{Y(Y_ALERO_S)-4:.1f}" style="text-anchor:middle">A</text>')
    add(f'<text class="h" x="{X(xa_):.1f}" y="{Y(Y_ALERO_N)-6:.1f}" style="text-anchor:middle">A</text>')

    ly = Y(Y_ALERO_S) + 62
    add(f'<line x1="{X(L)-150:.0f}" y1="{ly:.0f}" x2="{X(L)-120:.0f}" y2="{ly:.0f}" class="cumb"/><text class="ra" style="text-anchor:start" x="{X(L)-114:.0f}" y="{ly+4:.0f}">cumbrera</text>')
    add(f'<line x1="{X(L)-50:.0f}" y1="{ly:.0f}" x2="{X(L)-20:.0f}" y2="{ly:.0f}" class="cub"/><text class="ra" style="text-anchor:start" x="{X(L)-14:.0f}" y="{ly+4:.0f}">alero</text>')
    # ------------------------------------------------ corte A-A
    BZ = 1098
    def CX(y): return OX + (y - Y_ALERO_S) * S
    def CZ(z): return BZ - z * S
    def poly(pts, st):
        add(f'<polygon points="{" ".join(f"{CX(a):.1f},{CZ(b):.1f}" for a, b in pts)}" style="{st}"/>')
    def cl(y0, z0, y1, z1, st):
        add(f'<line x1="{CX(y0):.1f}" y1="{CZ(z0):.1f}" x2="{CX(y1):.1f}" y2="{CZ(z1):.1f}" style="{st}"/>')
    fino = "stroke:#1d2a26;stroke-width:1"
    add(f'<text class="h" x="{OX}" y="{CZ(ZR)-30:.0f}">CORTE A-A · TRANSVERSAL POR LA SALA</text>')
    cl(Y_ALERO_S - 0.6, 0, Y_ALERO_N + 2.0, 0, "stroke:#8a7f6c;stroke-width:1.6")
    # muro portante de fondo (en alzado, línea fina)
    poly([(E, FL), (E, zm(E)), (YR, zm(YR)), (D - E, zm(D - E)), (D - E, FL)], "fill:#efe9dd;stroke:#9a9384;stroke-width:1")
    # placa y relleno
    poly([(-GAL, 0), (D, 0), (D, FL), (-GAL, FL)], "fill:#cbbfa9;stroke:#1d2a26;stroke-width:1")
    for yy in (0.0, D):    # cimiento corrido
        poly([(yy - 0.25 + (E/2 if yy == 0 else -E/2), -0.45), (yy + 0.25 + (E/2 if yy == 0 else -E/2), -0.45),
              (yy + 0.25 + (E/2 if yy == 0 else -E/2), -0.15), (yy - 0.25 + (E/2 if yy == 0 else -E/2), -0.15)], "fill:#8a7f6c")
    # muros cortados: vano de puerta-ventana con muro encima del dintel
    for ya in (0.0, D - E):
        poly([(ya, FL + PUERTA), (ya + E, FL + PUERTA), (ya + E, zm(ya + E / 2)), (ya, zm(ya + E / 2))], "fill:#1d2a26")
        cl(ya + E / 2, FL, ya + E / 2, FL + PUERTA, "stroke:#5e8fa8;stroke-width:3")
    # cubierta: teja + correa
    tope = [(y, zr(y)) for y in (Y_ALERO_S, YR, Y_ALERO_N)]
    base = [(y, zr(y) - TEJA - CORREA) for y in (Y_ALERO_N, YR, Y_ALERO_S)]
    poly(tope + base, "fill:#a9532f;stroke:#1d2a26;stroke-width:1")
    # galería: columna (en alzado) y viga de borde (cortada)
    poly([(-GAL, FL), (-GAL + 0.15, FL), (-GAL + 0.15, zm(-GAL) - 0.2), (-GAL, zm(-GAL) - 0.2)], "fill:#7a5232")
    poly([(-GAL, zm(-GAL) - 0.2), (-GAL + 0.15, zm(-GAL) - 0.2), (-GAL + 0.15, zm(-GAL)), (-GAL, zm(-GAL))], "fill:#4a3a2c")
    poly([(-GAL, zm(-GAL) - 0.15), (0, zm(0) - 0.15), (0, zm(0)), (-GAL, zm(-GAL))], "fill:#7a5232")
    # canal norte
    poly([(Y_ALERO_N, zr(Y_ALERO_N) - 0.17), (Y_ALERO_N + 0.15, zr(Y_ALERO_N) - 0.17),
          (Y_ALERO_N + 0.15, zr(Y_ALERO_N) - 0.03), (Y_ALERO_N, zr(Y_ALERO_N) - 0.03)], "fill:#aeb5b8;stroke:#1d2a26;stroke-width:.8")
    # persona
    px, pz = CX(4.5), CZ(FL)
    add(f'<g stroke="#1d2a26" stroke-width="1.3" fill="none"><circle cx="{px:.1f}" cy="{pz-1.6*S:.1f}" r="5"/>'
        f'<line x1="{px:.1f}" y1="{pz-1.48*S:.1f}" x2="{px:.1f}" y2="{pz-0.85*S:.1f}"/>'
        f'<line x1="{px:.1f}" y1="{pz-0.85*S:.1f}" x2="{px-7:.1f}" y2="{pz:.1f}"/><line x1="{px:.1f}" y1="{pz-0.85*S:.1f}" x2="{px+7:.1f}" y2="{pz:.1f}"/>'
        f'<line x1="{px-9:.1f}" y1="{pz-1.25*S:.1f}" x2="{px+9:.1f}" y2="{pz-1.25*S:.1f}"/></g>')
    # ventilación cruzada
    add('<defs><marker id="fl" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="#5e8fa8"/></marker></defs>')
    add(f'<path d="M{CX(-2.0):.1f},{CZ(1.5):.1f} C{CX(2):.1f},{CZ(1.2):.1f} {CX(5):.1f},{CZ(2.4):.1f} {CX(9.6):.1f},{CZ(1.6):.1f}" '
        'fill="none" stroke="#5e8fa8" stroke-width="1.6" stroke-dasharray="6 4" marker-end="url(#fl)"/>')
    # niveles
    xn = Y_ALERO_N + 0.6
    for z, t in ((FL, f"N +{FL:.2f} piso terminado"), (FL + PUERTA, f"N +{FL+PUERTA:.2f} dintel"),
                 (zm(0), f"N +{zm(0):.2f} remate muro sur"), (zm(D), f"N +{zm(D):.2f} remate muro norte"), (ZR, f"N +{ZR:.2f} cumbrera")):
        cl(xn - 0.2, z, xn + 0.4, z, fino)
        add(f'<text class="ct" style="text-anchor:start" x="{CX(xn+0.5):.1f}" y="{CZ(z)+4:.1f}">{t}</text>')
    add(f'<text class="ra" x="{CX(-GAL/2):.1f}" y="{CZ(-0.75):.1f}">galería {GAL:.2f}</text>')
    add(f'<text class="ra" x="{CX(D/2):.1f}" y="{CZ(-0.75):.1f}">casa {D:.2f} · una crujía, sin columnas interiores</text>')
    add(f'<text class="ra" x="{CX(-GAL/2):.1f}" y="{CZ(zm(-GAL)-0.2)+16:.0f}">libre {zm(-GAL)-0.2-FL:.2f}</text>')

    # ------------------------------------------------ columna derecha
    cx0 = 1085
    def ptxt(y, s, cls="p", st=""): add(f'<text class="{cls}" x="{cx0}" y="{y}" style="{st}">{s}</text>')
    y = 150
    ptxt(y, "CONCEPTO", "h"); y += 24
    for s in T["concepto"]:
        ptxt(y, s); y += 18
    y += 16
    cerrada = sum((b - a) * D for a, b in c["volumenes"])
    zag = (L - sum(b - a for a, b in c["volumenes"])) * D
    galeria = L * GAL
    cub = (L + 2 * ALERO_X) * (Y_ALERO_N - Y_ALERO_S) * hypot(1, PEND)
    perim = sum(2 * ((b - a) + D) for a, b in c["volumenes"])
    acero = N_CORREAS * (L + 2 * ALERO_X) * KG_M_CORREA / 1000
    ptxt(y, "CUADRO DE ÁREAS", "h"); y += 22
    filas = [("Área construida cerrada", f"{cerrada:.1f} m²")]
    if zag:
        filas.append(("Zaguán cubierto", f"{zag:.1f} m²"))
    filas += [("Galería sur cubierta", f"{galeria:.1f} m²"), ("Cubierta (en pendiente)", f"{cub:.1f} m²"),
              ("Muro exterior (perímetro)", f"{perim:.1f} m"), ("Acero: solo correas C 150", f"≈ {acero:.1f} t")]
    for i, (k, v) in enumerate(filas):
        st = "font-weight:700;" if i == 0 else ""
        add(f'<text class="p" style="{st}" x="{cx0}" y="{y}">{k}</text><text class="p" style="{st}text-anchor:end" x="{cx0+375}" y="{y}">{v}</text>')
        add(f'<line x1="{cx0}" y1="{y+6}" x2="{cx0+375}" y2="{y+6}" stroke="#d8d0c2" stroke-width=".8"/>')
        y += 22
    y += 4
    ptxt(y, f"Cerrado: {cerrada:.0f} m² × $2.000.000 ≈ ${cerrada*2:.0f} M"); y += 18
    ext = galeria + zag
    ptxt(y, f"Galería{' y zaguán' if zag else ''}: {ext:.0f} m² a ~50 % ≈ ${ext*1:.0f} M (estimado)"); y += 18
    ptxt(y, "Cifras de referencia: validar con un maestro local.", st="fill:#8a7f6c"); y += 30
    ptxt(y, "SISTEMA CONSTRUCTIVO", "h"); y += 22
    for s in ["• Cimiento corrido y viga de cimentación.",
              "• Placa de contrapiso sobre relleno compactado,",
              "   piso en gres o tablón.",
              "• Muros en bloque de 15 cm confinados con",
              "   columnetas y vigas de amarre (NSR-10, título E).",
              "• Correas C 150 apoyadas en culatas y muros",
              "   portantes cada 3.60–4.80 m. Sin pórticos.",
              "• Teja termoacústica a dos aguas, pendiente 25 %.",
              "• Galería en madera inmunizada sobre pedestales."]:
        ptxt(y, s); y += 18
    y += 16
    ptxt(y, "CLAVES DE FUNCIONALIDAD", "h"); y += 22
    for s in T["claves"]:
        ptxt(y, s); y += 18

    # encabezado y escala
    add(f'<text class="tit" x="60" y="62">CASA LLANERA · {c["nombre"].split("·")[0].strip().upper()}</text>')
    add(f'<text class="sub" x="62" y="90">{c["nombre"].split("·")[1].strip()} · {T["sub"]} · Nuevo Horizonte, Yopal</text>')
    sx, sy = 1085, 1100
    for k in range(5):
        add(f'<rect x="{sx + k*S:.1f}" y="{sy:.1f}" width="{S}" height="6" fill="{"#1d2a26" if k % 2 == 0 else "#f6f3ec"}" stroke="#1d2a26" stroke-width=".8"/>')
    add(f'<text class="ct" x="{sx:.1f}" y="{sy+20:.1f}">0</text><text class="ct" x="{sx+5*S:.1f}" y="{sy+20:.1f}">5 m</text>')
    add(f'<text class="sub" x="60" y="{ALTO-24}" style="font-size:11.5px">Bosquejo conceptual sin valor para licencia. Normas supuestas (ocupación 30 %, 1 piso, retiros 5/3 m) por confirmar con la licencia de parcelación. '
        'Planos de licencia y diseño estructural (NSR-10) los firma un profesional matriculado.</text>')
    add('</svg>')
    Path(__file__).with_name(f"planta-{op}.svg").write_text("\n".join(out), encoding="utf-8")
    return {"cerrada": cerrada, "zaguan": zag, "galeria": galeria, "cubierta": cub, "perimetro": perim, "acero_t": acero}


if __name__ == "__main__":
    for op in OPCIONES:
        print(op, {k: round(v, 1) for k, v in lamina(op).items()})
