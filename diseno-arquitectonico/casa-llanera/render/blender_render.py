"""Render fotorrealista de la Casa Llanera con Blender (Cycles).

Uso (con el módulo bpy instalado):
  python blender_render.py <op1|op2> <vista: so|galeria|aerea> <salida.png> [ancho] [muestras]
Toma la geometría de ../modelo.py y le pone materiales, cielo físico, pasto, árboles y montañas.
"""
import math
import random
import sys
from pathlib import Path

import bpy
import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from modelo import construir, OPCIONES, D, GAL, FL, Y_ALERO_N  # noqa: E402

OP, VISTA, SALIDA = sys.argv[1], sys.argv[2], sys.argv[3]
ANCHO = int(sys.argv[4]) if len(sys.argv) > 4 else 1600
MUESTRAS = int(sys.argv[5]) if len(sys.argv) > 5 else 128
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
esc = bpy.context.scene
L = OPCIONES[OP]["L"]
cx = L / 2


# ------------------------------------------------------------------ materiales
def nodos(nombre):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    return m, nt, p


def coords(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    return tc.outputs["Object"]


def mezcla_color(nt, fac, c1, c2):
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*c1, 1)
    r.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(fac, r.inputs["Fac"])
    return r.outputs["Color"]


def ruido(nt, co, escala, detalle=6.0):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = escala
    n.inputs["Detail"].default_value = detalle
    nt.links.new(co, n.inputs["Vector"])
    return n.outputs["Fac"]


def relieve(nt, p, altura, fuerza, dist=0.02):
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = fuerza
    b.inputs["Distance"].default_value = dist
    nt.links.new(altura, b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def mat_pañete(nombre, c1="#f1ede4", c2="#e2dacb"):
    m, nt, p = nodos(nombre)
    co = coords(nt)
    nt.links.new(mezcla_color(nt, ruido(nt, co, 3.0), srgb(c1), srgb(c2)), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.85
    relieve(nt, p, ruido(nt, co, 60.0, 10), 0.12, 0.004)
    return m


def mat_ladrillo():
    m, nt, p = nodos("ladrillo")
    co = coords(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*srgb("#a5512f"), 1)
    br.inputs["Color2"].default_value = (*srgb("#8a3f22"), 1)
    br.inputs["Mortar"].default_value = (*srgb("#cfc6b6"), 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Brick Width"].default_value = 0.30
    br.inputs["Row Height"].default_value = 0.10
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    nt.links.new(co, mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.9
    relieve(nt, p, br.outputs["Fac"], 0.5, 0.01)
    return m


def mat_baldosa(nombre, c1, c2, tam=0.33):
    m, nt, p = nodos(nombre)
    co = coords(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Color1"].default_value = (*srgb(c1), 1)
    br.inputs["Color2"].default_value = (*srgb(c2), 1)
    br.inputs["Mortar"].default_value = (*srgb("#b9a993"), 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Brick Width"].default_value = tam
    br.inputs["Row Height"].default_value = tam
    nt.links.new(co, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.45
    relieve(nt, p, br.outputs["Fac"], 0.3, 0.005)
    return m


def mat_teja():
    m, nt, p = nodos("teja")
    co = coords(nt)
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "X"
    w.inputs["Scale"].default_value = 1.0
    sc = nt.nodes.new("ShaderNodeMapping")
    sc.inputs["Scale"].default_value = (1 / 0.19 / 1.0, 1, 1)   # onda cada ~19 cm
    nt.links.new(co, sc.inputs["Vector"])
    nt.links.new(sc.outputs["Vector"], w.inputs["Vector"])
    base = mezcla_color(nt, ruido(nt, co, 1.5), srgb("#b85a30"), srgb("#93432a"))
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.25
    nt.links.new(base, mix.inputs["A"])
    mix.inputs["B"].default_value = (*srgb("#7a3620"), 1)
    nt.links.new(w.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.55
    relieve(nt, p, w.outputs["Fac"], 0.6, 0.03)
    return m


def mat_madera(nombre="madera", c1="#6b4426", c2="#3f2614"):
    m, nt, p = nodos(nombre)
    co = coords(nt)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 18)
    nt.links.new(co, mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexWave")
    n.inputs["Scale"].default_value = 6
    n.inputs["Distortion"].default_value = 6
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    nt.links.new(mezcla_color(nt, n.outputs["Fac"], srgb(c1), srgb(c2)), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.6
    return m


def mat_simple(nombre, color, rug=0.5, metal=0.0):
    m, nt, p = nodos(nombre)
    p.inputs["Base Color"].default_value = (*srgb(color), 1)
    p.inputs["Roughness"].default_value = rug
    p.inputs["Metallic"].default_value = metal
    return m


def mat_vidrio():
    m, nt, p = nodos("vidrio")
    p.inputs["Base Color"].default_value = (*srgb("#d8e6ea"), 1)
    p.inputs["Roughness"].default_value = 0.0
    p.inputs["Transmission Weight"].default_value = 1.0
    p.inputs["IOR"].default_value = 1.45
    return m


def mat_pasto_suelo():
    m, nt, p = nodos("suelo")
    co = coords(nt)
    f = ruido(nt, co, 0.08, 4)
    c = mezcla_color(nt, f, srgb("#4d6e26"), srgb("#7d8a3c"))
    nt.links.new(c, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.95
    relieve(nt, p, ruido(nt, co, 25, 8), 0.6, 0.02)
    return m


def mat_hoja(nombre, c1, c2):
    m, nt, p = nodos(nombre)
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(mezcla_color(nt, oi.outputs["Random"], srgb(c1), srgb(c2)), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.6
    p.inputs["Subsurface Weight"].default_value = 0.0
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = (*srgb("#6c8f2a"), 1)
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = 0.3
    out = nt.nodes["Material Output"]
    nt.links.new(p.outputs["BSDF"], mx.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def mat_pasto_hebra():
    m, nt, p = nodos("hebra")
    hi = nt.nodes.new("ShaderNodeHairInfo")
    c = mezcla_color(nt, hi.outputs["Random"], srgb("#3f6a1c"), srgb("#7f963a"))
    nt.links.new(c, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.7
    return m


def mat_montaña(color):
    m, nt, p = nodos("montaña")
    co = coords(nt)
    nt.links.new(mezcla_color(nt, ruido(nt, co, 0.01, 6), srgb(color), srgb("#6f8a76")), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 1.0
    return m


M = {
    "muro": mat_pañete("pañete"),
    "muro_int": mat_pañete("pañete_int", "#f4f1ea", "#ebe5d9"),
    "concreto": mat_ladrillo(),          # el pedestal de la casa: ladrillo a la vista
    "gres": mat_baldosa("gres", "#b5603a", "#a1502f"),
    "teja": mat_teja(),
    "teja_osc": mat_simple("caballete", "#6a2c1a", 0.6),
    "madera_estr": mat_madera(),
    "madera": mat_madera("madera_mueble", "#8a5a34", "#5c3a20"),
    "marco": mat_simple("marco", "#2b2420", 0.4, 0.6),
    "vidrio": mat_vidrio(),
    "acero": mat_simple("acero", "#1d1f20", 0.45, 0.8),
    "galvanizado": mat_simple("galvanizado", "#9aa2a6", 0.35, 0.9),
    "tanque": mat_simple("tanque", "#2c3b2f", 0.5),
    "mueble": mat_simple("mueble", "#ddd3c2", 0.7),
    "tela": mat_simple("tela", "#b8a88e", 0.9),
}
HOJA = mat_hoja("hoja", "#24461a", "#56782a")
HOJA2 = mat_hoja("hoja2", "#3d6b25", "#8aa63a")

# ------------------------------------------------------------------ geometría de la casa
CARAS = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
grupos = {}
for pz in construir(OP)["piezas"]:
    if pz["capa"] in ("terreno", "arboles", "tanque"):
        continue
    mat = pz["mat"]
    if pz["capa"] in ("confinamiento", "muros"):
        mat = "muro"
    if pz["capa"] == "galeria" and pz["t"] == "box" and (pz["b"][2] - pz["a"][2]) > 1.5:
        mat = "acero"   # columnas de la galería en tubo metálico negro, como en obra
    if pz["t"] == "box":
        a, b = pz["a"], pz["b"]
        pts = [(a[0], a[1], a[2]), (b[0], a[1], a[2]), (b[0], b[1], a[2]), (a[0], b[1], a[2]),
               (a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], b[1], b[2]), (a[0], b[1], b[2])]
    else:
        pts = [tuple(p) for p in pz["p"]]
    grupos.setdefault(mat, []).append(pts)

for mat, lista in grupos.items():
    bm = bmesh.new()
    for pts in lista:
        vs = [bm.verts.new(p) for p in pts]
        for f in CARAS:
            try:
                bm.faces.new([vs[i] for i in f])
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(mat)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(mat, me)
    ob.data.materials.append(M.get(mat, M["mueble"]))
    esc.collection.objects.link(ob)
    if mat in ("muro", "muro_int", "concreto", "madera_estr", "teja"):
        bv = ob.modifiers.new("bisel", "BEVEL")
        bv.width = 0.008 if mat != "teja" else 0.004
        bv.segments = 2
        bv.limit_method = "ANGLE"

# escalones frente a la entrada y sendero en piedra
def caja(nombre, a, b, mat):
    bpy.ops.mesh.primitive_cube_add(location=[(a[i] + b[i]) / 2 for i in range(3)])
    o = bpy.context.object
    o.scale = [(b[i] - a[i]) / 2 for i in range(3)]
    o.name = nombre
    o.data.materials.append(mat)
    return o


xe = 6.0 if OP == "op1" else 8.7
caja("escalon1", (xe - 1.2, -GAL - 0.6, 0), (xe + 1.2, -GAL, 0.2), M["concreto"])
caja("escalon1b", (xe - 1.2, -GAL - 0.62, 0.18), (xe + 1.2, -GAL, 0.21), M["gres"])
piedra = mat_baldosa("piedra", "#8f8676", "#7a7264", 0.6)
for k in range(14):
    y = -GAL - 1.1 - k * 0.85
    caja(f"laja{k}", (xe - 0.45 + random.uniform(-.08, .08), y - 0.3, -0.02), (xe + 0.45 + random.uniform(-.08, .08), y + 0.3, 0.025), piedra)

# galería: butacas, mesa y materas
madera_m = M["madera"]
tela_m = mat_simple("cojin", "#e6dccb", 0.95)
for x0 in (xe - 3.4, xe + 1.9):
    caja("butaca", (x0, -1.6, FL), (x0 + 0.75, -0.85, FL + 0.42), madera_m)
    caja("cojin", (x0 + 0.05, -1.55, FL + 0.42), (x0 + 0.70, -0.9, FL + 0.52), tela_m)
    caja("espaldar", (x0, -0.92, FL + 0.42), (x0 + 0.75, -0.85, FL + 0.85), madera_m)
caja("mesa", (xe - 2.3, -1.5, FL), (xe - 1.6, -0.95, FL + 0.45), madera_m)
barro = mat_simple("matera", "#9a4a2a", 0.8)
for x in (0.4, L - 0.4, xe - 1.6, xe + 1.6):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.5, location=(x, -2.1, FL + 0.25))
    bpy.context.object.data.materials.append(barro)

# luces interiores cálidas
for x in [v for v in OPCIONES[OP]["apoyos"][:-1]]:
    bpy.ops.object.light_add(type="POINT", location=(x + 1.8, 2.5, 2.6))
    bpy.context.object.visible_glossy = False
    lz = bpy.context.object.data
    lz.energy = 450
    lz.color = (1.0, 0.78, 0.55)
    lz.shadow_soft_size = 0.3

# ------------------------------------------------------------------ terreno, pasto, montañas
bpy.ops.mesh.primitive_plane_add(size=600, location=(cx, 3, 0))
suelo = bpy.context.object
suelo.data.materials.append(mat_pasto_suelo())

bpy.ops.mesh.primitive_plane_add(size=1, location=(cx, 0, 0.001))
cesped = bpy.context.object
cesped.scale = (60, 44, 1)
bpy.ops.object.transform_apply(scale=True)
cesped.data.materials.append(M["mueble"])
cesped.data.materials.append(mat_pasto_hebra())
ps = cesped.modifiers.new("pasto", "PARTICLE_SYSTEM").particle_system
st = ps.settings
st.type = "HAIR"
st.count = 300000
st.hair_length = 0.08
st.use_advanced_hair = True
st.material = 2
st.child_type = "INTERPOLATED"
st.child_percent = 4
st.rendered_child_count = 5
st.child_length = 1.0
st.child_length_threshold = 0.3
st.roughness_2 = 0.02
st.roughness_endpoint = 0.02
st.brownian_factor = 0.01
st.root_radius = 1.0
st.tip_radius = 0.0
st.radius_scale = 0.004
st.use_rotations = True
st.normal_factor = 1.0
st.tangent_factor = 0.0
st.factor_random = 0.03
st.hair_length = 0.08
cesped.show_instancer_for_render = False
st.display_step = 2
st.render_step = 3


def montaña(x, y, sx, sy, h, color, semilla):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1, location=(x, y, -h * 0.25))
    o = bpy.context.object
    o.scale = (sx, sy, h)
    bpy.ops.object.transform_apply(scale=True)
    tx = bpy.data.textures.new(f"mont{semilla}", "CLOUDS")
    tx.noise_scale = 0.35
    tx.noise_depth = 5
    dm = o.modifiers.new("relieve", "DISPLACE")
    dm.texture = tx
    dm.strength = h * 0.35
    dm.texture_coords = "GLOBAL"
    tx.noise_scale = 120
    o.data.materials.append(mat_montaña(color))
    return o


montaña(cx + 380, 760, 520, 170, 230, "#5d7a5a", 1)
montaña(cx - 180, 820, 420, 160, 300, "#66806a", 2)
montaña(cx + 900, 620, 380, 150, 160, "#6b8570", 3)
montaña(cx - 650, 560, 380, 140, 150, "#6b8570", 4)


# ------------------------------------------------------------------ vegetación
def hoja_base(nombre, tam):
    bpy.ops.mesh.primitive_plane_add(size=tam, location=(0, 0, -50))
    o = bpy.context.object
    o.name = nombre
    o.scale = (1.0, 0.45, 1)
    o.data.materials.append(HOJA)
    return o


H1 = hoja_base("hoja_a", 0.22)
H2 = hoja_base("hoja_b", 0.35)


def arbol(x, y, h, r, nhojas=70000, hoja=H1):
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.05 * h, radius2=0.025 * h, depth=h * 0.6, location=(x, y, h * 0.3))
    bpy.context.object.data.materials.append(M["madera_estr"])
    for k in range(5):
        ang = k * 2 * math.pi / 5 + random.uniform(-.3, .3)
        lr = r * 0.75
        z0 = h * 0.5
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.022 * h, radius2=0.006 * h, depth=lr,
                                        location=(x + math.cos(ang) * lr * 0.35, y + math.sin(ang) * lr * 0.35, z0 + lr * 0.35))
        rama = bpy.context.object
        rama.rotation_euler = (0, math.radians(45), ang)
        rama.data.materials.append(M["madera_estr"])
    n = 12
    for k in range(n):
        ang = k * 2 * math.pi / n + random.uniform(-.3, .3)
        d = r * random.uniform(0.35, 0.8) if k else 0
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r * random.uniform(.28, .42),
                                              location=(x + math.cos(ang) * d, y + math.sin(ang) * d, h * 0.74 + random.uniform(-.6, .6)))
        cop = bpy.context.object
        cop.scale = (1, 1, 0.45)
        bpy.ops.object.transform_apply(scale=True)
        s_ = cop.modifiers.new("hojas", "PARTICLE_SYSTEM").particle_system.settings
        s_.type = "HAIR"
        s_.count = nhojas // n
        s_.render_type = "OBJECT"
        s_.instance_object = hoja
        s_.particle_size = 0.45
        s_.size_random = 0.5
        s_.use_rotations = True
        s_.rotation_mode = "NOR"
        s_.phase_factor_random = 2.0
        s_.rotation_factor_random = 0.6
        s_.emit_from = "VOLUME"
        cop.show_instancer_for_render = False


ARBOLES = [(-9, 7, 11, 5.5), (L + 10, -4, 9, 4.5), (-5, 17, 13, 6.5), (cx + 3, 19, 12, 6), (L + 13, 10, 10, 5),
           (-16, -6, 8, 4), (L + 26, 30, 12, 6), (-28, 26, 12, 6), (cx - 20, 40, 14, 7), (L + 4, 32, 13, 6)]
for x, y, h, r in ARBOLES:
    arbol(x, y, h, r)
# arbustos frente a la galería
for x, y in [(-1.6, -3.4), (-1.0, -1.2), (L + 1.4, -3.2), (L + 1.2, -1.0), (xe - 2.2, -3.6), (xe + 2.3, -3.5)]:
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.6, location=(x, y, 0.45))
    a = bpy.context.object
    a.scale = (1, 1, 0.8)
    bpy.ops.object.transform_apply(scale=True)
    s = a.modifiers.new("hojas", "PARTICLE_SYSTEM").particle_system.settings
    s.type = "HAIR"
    s.count = 1800
    s.render_type = "OBJECT"
    s.instance_object = H1
    s.particle_size = 0.6
    s.size_random = 0.5
    s.use_rotations = True
    s.rotation_mode = "NOR"
    s.phase_factor_random = 2.0
    s.emit_from = "VOLUME"
    a.show_instancer_for_render = False

# ------------------------------------------------------------------ cielo y sol
mundo = bpy.data.worlds.new("cielo")
esc.world = mundo
mundo.use_nodes = True
wn = mundo.node_tree
cielo = wn.nodes.new("ShaderNodeTexSky")
for tipo in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING"):
    try:
        cielo.sky_type = tipo
        break
    except TypeError:
        continue
ELEV, ROT = math.radians(11), math.radians(212)   # sol bajo del occidente-suroccidente
for attr, val in (("sun_elevation", ELEV), ("sun_rotation", ROT), ("altitude", 300.0), ("air_density", 1.2), ("aerosol_density", 2.0)):
    if hasattr(cielo, attr):
        setattr(cielo, attr, val)
if hasattr(cielo, "sun_disc"):
    cielo.sun_disc = False
bg = wn.nodes["Background"]
bg.inputs["Strength"].default_value = 0.4
tcw = wn.nodes.new("ShaderNodeTexCoord")
mpw = wn.nodes.new("ShaderNodeMapping")
mpw.inputs["Scale"].default_value = (1.0, 1.0, 4.0)
wn.links.new(tcw.outputs["Generated"], mpw.inputs["Vector"])
nz = wn.nodes.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 2.2
nz.inputs["Detail"].default_value = 10
nz.inputs["Roughness"].default_value = 0.6
wn.links.new(mpw.outputs["Vector"], nz.inputs["Vector"])
rmp = wn.nodes.new("ShaderNodeValToRGB")
rmp.color_ramp.elements[0].position = 0.52
rmp.color_ramp.elements[1].position = 0.72
wn.links.new(nz.outputs["Fac"], rmp.inputs["Fac"])
sep = wn.nodes.new("ShaderNodeSeparateXYZ")
wn.links.new(tcw.outputs["Generated"], sep.inputs["Vector"])
alto = wn.nodes.new("ShaderNodeMapRange")
alto.inputs["From Min"].default_value = 0.02
alto.inputs["From Max"].default_value = 0.25
wn.links.new(sep.outputs["Z"], alto.inputs["Value"])
mul = wn.nodes.new("ShaderNodeMath")
mul.operation = "MULTIPLY"
wn.links.new(rmp.outputs["Color"], mul.inputs[0])
wn.links.new(alto.outputs["Result"], mul.inputs[1])
mixc = wn.nodes.new("ShaderNodeMix")
mixc.data_type = "RGBA"
wn.links.new(mul.outputs["Value"], mixc.inputs["Factor"])
wn.links.new(cielo.outputs["Color"], mixc.inputs["A"])
mixc.inputs["B"].default_value = (2.2, 1.9, 1.7, 1)
wn.links.new(mixc.outputs["Result"], bg.inputs["Color"])

bpy.ops.object.light_add(type="SUN")
sol = bpy.context.object
sol.data.energy = 9.0
sol.data.color = (1.0, 0.70, 0.45)
sol.data.angle = math.radians(1.2)
# dirección: la luz viene del azimut ROT (medido desde +x hacia +y) con elevación ELEV
sol.rotation_euler = (math.pi / 2 - ELEV, 0, ROT - math.pi / 2 + math.pi)
sol.rotation_euler = (0, 0, 0)
dirx, diry, dirz = math.cos(ELEV) * math.cos(ROT), math.cos(ELEV) * math.sin(ROT), math.sin(ELEV)
import mathutils  # noqa: E402
sol.rotation_euler = mathutils.Vector((-dirx, -diry, -dirz)).to_track_quat("-Z", "Y").to_euler()

# ------------------------------------------------------------------ cámara
CAMS = {
    "so": ((cx - 11.5, -13.5, 1.55), (cx + 1.0, 0.5, 2.0), 24),
    "galeria": ((-1.4, -1.5, 1.6), (L * 0.75, -1.0, 2.0), 20) if OP == "op1" else ((8.7, -7.5, 1.6), (8.7, 6, 2.2), 22),
    "aerea": ((cx - 16, -24, 15), (cx, 3, 1.5), 30),
}
eye, tgt, lente = CAMS.get(VISTA, CAMS["so"])
bpy.ops.object.camera_add(location=eye)
cam = bpy.context.object
cam.data.lens = lente
cam.data.sensor_width = 36
cam.rotation_euler = (mathutils.Vector(tgt) - mathutils.Vector(eye)).to_track_quat("-Z", "Y").to_euler()
esc.camera = cam

# ------------------------------------------------------------------ render
esc.render.engine = "CYCLES"
esc.cycles.device = "CPU"
esc.cycles.samples = MUESTRAS
esc.cycles.use_adaptive_sampling = True
esc.cycles.adaptive_threshold = 0.02
esc.cycles.use_denoising = True
esc.cycles.max_bounces = 6
esc.cycles.transparent_max_bounces = 8
esc.render.resolution_x = ANCHO
esc.render.resolution_y = int(ANCHO * 9 / 16)
esc.render.film_transparent = False
try:
    esc.view_settings.view_transform = "AgX"
    esc.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
    pass
esc.view_settings.exposure = 0.35
esc.render.image_settings.file_format = "PNG"
esc.render.filepath = SALIDA
import os
if VISTA == "video":
    # recorrido: la cámara avanza en arco desde el suroccidente hacia la galería
    cam.data.lens = 24
    nf = int(os.environ.get("CUADROS", "120"))
    esc.frame_start, esc.frame_end = 1, nf
    esc.render.fps = 24
    objetivo = bpy.data.objects.new("objetivo", None)
    esc.collection.objects.link(objetivo)
    for k, (t, pos, mira) in enumerate([(1, (cx - 17, -17, 2.2), (cx, 1.0, 2.0)),
                                        (nf, (cx - 4.5, -10.5, 1.6), (cx + 2.5, 0.5, 2.0))]):
        cam.location = pos
        objetivo.location = mira
        cam.keyframe_insert("location", frame=t)
        objetivo.keyframe_insert("location", frame=t)
    tr = cam.constraints.new("TRACK_TO")
    tr.target = objetivo
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    esc.render.filepath = SALIDA + "/f_"
    esc.render.image_settings.file_format = "JPEG"
    esc.render.image_settings.quality = 92
    ini = int(os.environ.get("DESDE", "1"))
    fin = int(os.environ.get("HASTA", str(nf)))
    for f in range(ini, fin + 1):
        esc.frame_set(f)
        esc.render.filepath = f"{SALIDA}/f_{f:04d}.jpg"
        bpy.ops.render.render(write_still=True)
    raise SystemExit
if os.environ.get("SOLO_BLEND"):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SOLO_BLEND"])
    raise SystemExit
bpy.ops.render.render(write_still=True)
print("ok", SALIDA)
