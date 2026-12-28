"""Cena curta de teste no estilo maquete: mesa de madeira, máquina de refrigerante, garrafas de vidro, um boneco com
casaco de tecido e pele, dois refletores com sombra e câmera que anda. A mesma cena serve às três formas medidas."""
import math
import sys
import time

import bpy

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in args)
SAMPLES = int(OPT.get("samples", 16))
RES = OPT.get("res", "1080x1920")
F0, F1 = int(OPT.get("f0", 1)), int(OPT.get("f1", 90))
OUT = OPT.get("out", "/home/claude/bl/out/cy_")
ENGINE = OPT.get("engine", "CYCLES")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
W, H = map(int, RES.split("x"))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.fps = 30
sc.frame_start, sc.frame_end = F0, F1


def mat(nome, cor, rough=0.5, metal=0.0, sss=0.0, trans=0.0, ior=1.45, bump=None):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    if bump:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = bump[0]
        bm = nt.nodes.new("ShaderNodeBump")
        bm.inputs["Strength"].default_value = bump[1]
        nt.links.new(tex.outputs["Fac"], bm.inputs["Height"])
        nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
        if len(bump) > 2:  # mancha de cor (veio da madeira, trama do tecido)
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["A"].default_value = (*cor, 1)
            mix.inputs["B"].default_value = (*bump[2], 1)
            nt.links.new(tex.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def add(obj, m=None, bevel=0.0, smooth=True):
    if m:
        obj.data.materials.append(m)
    if bevel:
        md = obj.modifiers.new("b", "BEVEL")
        md.width, md.segments = bevel, 3
    if smooth and hasattr(obj.data, "polygons"):
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj


def cubo(loc, esc, m, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.scale = esc
    bpy.ops.object.transform_apply(scale=True)
    return add(o, m, bevel)


MAD = mat("madeira", (0.42, 0.24, 0.12), 0.55, bump=(18, 0.25, (0.30, 0.16, 0.07)))
PAREDE = mat("parede", (0.86, 0.78, 0.62), 0.9, bump=(40, 0.08))
VERM = mat("maquina", (0.75, 0.06, 0.05), 0.35)
CROMO = mat("cromo", (0.8, 0.8, 0.82), 0.2, metal=1)
VIDRO = mat("vidro", (0.35, 0.75, 0.45), 0.05, trans=1.0, ior=1.5)
LIQ = mat("refri", (0.12, 0.04, 0.02), 0.1, trans=0.6, ior=1.33)
PELE = mat("pele", (0.85, 0.60, 0.45), 0.5, sss=0.25)
CASACO = mat("casaco", (0.12, 0.35, 0.55), 0.85, bump=(220, 0.35, (0.09, 0.27, 0.45)))
CALCA = mat("calca", (0.18, 0.16, 0.2), 0.8, bump=(260, 0.25))
OLHO = mat("olho", (0.02, 0.02, 0.02), 0.1)
BRANCO = mat("branco", (0.95, 0.95, 0.92), 0.3)
MOEDA = mat("moeda", (0.72, 0.55, 0.25), 0.3, metal=1)

# mesa e parede do fundo (a maquete: tudo pequeno, visto de perto)
cubo((0, 0, -0.1), (3, 2, 0.1), MAD, 0.02)
cubo((0, 1.6, 1.4), (3, 0.05, 1.6), PAREDE, 0)
# máquina de refrigerante
cubo((0.75, 0.9, 0.85), (0.45, 0.35, 0.85), VERM, 0.06)
cubo((0.75, 0.54, 1.15), (0.33, 0.02, 0.35), BRANCO, 0.02)
cubo((0.75, 0.53, 0.45), (0.25, 0.02, 0.12), CROMO, 0.02)
for i in range(3):  # garrafas no visor
    bpy.ops.mesh.primitive_cylinder_add(radius=0.055, depth=0.32, location=(0.55 + i * 0.2, 0.5, 1.12))
    add(bpy.context.object, VIDRO, 0.02)
# garrafa na mesa, com refrigerante pela metade
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.42, location=(0.1, -0.35, 0.21))
add(bpy.context.object, VIDRO, 0.03)
bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=0.2, location=(0.1, -0.35, 0.11))
add(bpy.context.object, LIQ)
bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.012, location=(0.35, -0.55, 0.006))
add(bpy.context.object, MOEDA, 0.004)

# boneco: corpo com casaco, cabeça com pele, olhos, pernas
boneco = []
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.5, location=(-0.62, 0.05, 0.25))
boneco.append(add(bpy.context.object, CALCA, 0.03))
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.5, location=(-0.42, 0.05, 0.25))
boneco.append(add(bpy.context.object, CALCA, 0.03))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=(-0.52, 0.05, 0.78))
o = bpy.context.object
o.scale = (1, 0.8, 1.25)
boneco.append(add(o, CASACO))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.26, location=(-0.52, 0.0, 1.35))
cab = add(bpy.context.object, PELE)
boneco.append(cab)
for dx in (-0.09, 0.09):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(-0.52 + dx, -0.22, 1.4))
    boneco.append(add(bpy.context.object, BRANCO))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028, location=(-0.52 + dx, -0.265, 1.4))
    boneco.append(add(bpy.context.object, OLHO))
bpy.ops.object.empty_add(location=(-0.52, 0.05, 0.0))
raiz = bpy.context.object
for p in boneco:
    p.parent = raiz
    p.matrix_parent_inverse = raiz.matrix_world.inverted()
# atuação: dá um passo e pula de leve, a cabeça vira para a garrafa
for f, x, z, rz in ((F0, -0.7, 0.0, 0), (30, -0.5, 0.0, -10), (45, -0.45, 0.12, -20), (60, -0.4, 0.0, -25), (90, -0.4, 0.0, -25)):
    raiz.location = (x, 0.05, z)
    raiz.rotation_euler = (0, 0, math.radians(rz))
    raiz.keyframe_insert("location", frame=f)
    raiz.keyframe_insert("rotation_euler", frame=f)

# luz: dois refletores com sombra macia e uma luz de preenchimento
def luz(tipo, loc, alvo, energia, cor=(1, 1, 1), tam=0.3, angulo=None):
    bpy.ops.object.light_add(type=tipo, location=loc)
    lu = bpy.context.object
    lu.data.energy = energia
    lu.data.color = cor
    if tipo in ("SPOT", "AREA"):
        lu.data.shadow_soft_size = tam if tipo == "SPOT" else 0
        if tipo == "AREA":
            lu.data.size = tam
        if angulo:
            lu.data.spot_size = math.radians(angulo)
            lu.data.spot_blend = 0.4
    d = bpy.data.objects.new("alvo", None)
    sc.collection.objects.link(d)
    d.location = alvo
    c = lu.constraints.new("TRACK_TO")
    c.target = d
    return lu


luz("SPOT", (-1.6, -2.2, 3.2), (0, 0.3, 0.6), 900, (1.0, 0.86, 0.68), 0.35, 55)
luz("SPOT", (2.2, -1.5, 2.6), (0.6, 0.6, 0.9), 450, (0.7, 0.82, 1.0), 0.5, 45)
luz("AREA", (0, -3, 1.5), (0, 0, 0.8), 60, (1, 1, 1), 3)
sc.world = bpy.data.worlds.new("mundo")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.05, 0.07, 1)

# câmera: anda devagar em direção ao boneco, foco nele, pouca profundidade (cara de miniatura)
bpy.ops.object.camera_add(location=(0, -4.2, 1.2))
cam = bpy.context.object
sc.camera = cam
cam.data.lens = 50
cam.data.dof.use_dof = True
cam.data.dof.focus_object = cab
cam.data.dof.aperture_fstop = 1.6
alvo = bpy.data.objects.new("olhar", None)
sc.collection.objects.link(alvo)
alvo.location = (-0.1, 0.3, 0.85)
cam.constraints.new("TRACK_TO").target = alvo
for f, y, x in ((F0, -4.2, 0.3), (90, -3.3, -0.1)):
    cam.location = (x, y, 1.2)
    cam.keyframe_insert("location", frame=f)

if ENGINE == "CYCLES":
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 6
    sc.cycles.transmission_bounces = 6
    sc.render.use_persistent_data = True
else:
    sc.render.engine = ENGINE
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 92
sc.render.filepath = OUT
t = time.time()
bpy.ops.render.render(animation=True)
n = F1 - F0 + 1
print(f"MEDIDA engine={ENGINE} res={RES} samples={SAMPLES} quadros={n} total={time.time() - t:.1f}s por_quadro={(time.time() - t) / n:.2f}s")
