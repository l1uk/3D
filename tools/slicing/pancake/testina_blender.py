"""Scena Blender per controllare la testina: CAD della testa + scatole, render PNG e file .blend.

Si lancia con Blender (non col venv), da tools/slicing/pancake/testina_render.sh:
  blender -b --factory-startup --python tools/slicing/pancake/testina_blender.py -- CARTELLA ID [STAMPANTE.glb]
Unita': 1 unita' di Blender = 1 mm (scena impostata in millimetri). Assi: X destra, Y retro, Z alto,
origine sulla punta dell'ugello.
"""
import math, os, sys
import bpy
from mathutils import Vector

arg = sys.argv[sys.argv.index("--") + 1:]
CART, ID = arg[0], arg[1]
STAMPANTE = arg[2] if len(arg) > 2 else None

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def importa(path, nome_coll):
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    nuovi = [o for o in bpy.data.objects if o not in prima]
    coll = bpy.data.collections.new(nome_coll); sc.collection.children.link(coll)
    for o in nuovi:
        for c in o.users_collection:
            c.objects.unlink(o)
        coll.objects.link(o)
    return coll, nuovi


def materiale(nome, rgba, trasparente):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba[:3] + (1,)
    bsdf.inputs["Alpha"].default_value = rgba[3]
    bsdf.inputs["Roughness"].default_value = 0.6
    m.diffuse_color = rgba
    if trasparente:
        m.blend_method = "BLEND"; m.show_transparent_back = False
    return m


grigio = materiale("CAD", (0.55, 0.55, 0.58, 1), False)
cat = {"nozzle": materiale("scatole ugello", (1.0, 0.75, 0.0, 0.55), True),
       "block": materiale("scatole blocco", (1.0, 0.15, 0.1, 0.45), True),
       "duct": materiale("scatole carter/convogliatore", (0.1, 0.45, 1.0, 0.30), True),
       "altro": materiale("scatole altro", (0.2, 0.85, 0.3, 0.30), True),
       "x_gantry": materiale("scatola trave X", (0.6, 0.6, 0.6, 0.25), True)}

c_cad, cad = importa(os.path.join(CART, f"{ID}_testa.glb"), "CAD testa (dallo STEP)")
for o in cad:
    if o.type == "MESH":
        o.data.materials.clear(); o.data.materials.append(grigio)
c_box, boxes = importa(os.path.join(CART, f"{ID}_scatole.glb"), "Scatole testina (JSON)")
sotto = {}
for o in boxes:
    if o.type != "MESH":
        continue
    k = next((k for k in cat if k in o.name.split(" ")[1]), "altro")
    o.data.materials.clear(); o.data.materials.append(cat[k])
    if k not in sotto:
        sotto[k] = bpy.data.collections.new(f"scatole {k}"); c_box.children.link(sotto[k])
    c_box.objects.unlink(o); sotto[k].objects.link(o)
# piano del pezzo stampato (Z = 0, la quota della punta) per riferimento
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0))
piano = bpy.context.object; piano.name = "Piano Z=0 (punta)"
piano.data.materials.append(materiale("piano", (0.9, 0.9, 0.85, 0.25), True))

# luce e mondo
w = bpy.data.worlds.new("mondo"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.92, 0.92, 0.94, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
for rot in ((50, 0, 30), (60, 0, 210)):
    bpy.ops.object.light_add(type="SUN", rotation=[math.radians(a) for a in rot])
    bpy.context.object.data.energy = 3

if os.environ.get("RENDER") == "cycles":       # piu' bello ma lento su CPU (minuti per vista)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"; sc.cycles.samples = 48; sc.cycles.use_denoising = False   # niente OpenImageDenoise
else:                                          # EEVEE: pochi secondi per vista
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 32
sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
sc.render.film_transparent = False

cam_data = bpy.data.cameras.new("camera"); cam_data.type = "ORTHO"; cam_data.clip_end = 5000
cam = bpy.data.objects.new("camera", cam_data); sc.collection.objects.link(cam); sc.camera = cam

VISTE = {   # nome: (direzione da cui si guarda, centro, larghezza inquadrata in mm)
    "davanti":         ((0, -1, 0), (0, 0, 30), 110),
    "lato_destro":     ((1, 0, 0), (0, 5, 30), 110),
    "iso":             ((1, -1.3, 0.8), (0, 0, 30), 130),
    "da_sotto":        ((0, 0, -1), (0, 0, 0), 110),
    "zoom_davanti":    ((0, -1, 0), (0, 0, 6), 40),
    "zoom_lato":       ((1, 0, 0), (0, -5, 6), 40),
}
dest = os.path.join(CART, "render", "grezzi"); os.makedirs(dest, exist_ok=True)
from bpy_extras.object_utils import world_to_camera_view
meta = {}
for nome, (d, centro, larg) in VISTE.items():
    d = Vector(d).normalized(); c = Vector(centro)
    cam.location = c + d * 600
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()     # guarda verso il centro, Z in alto
    cam_data.ortho_scale = larg
    bpy.context.view_layer.update()
    # dove finiscono nell'immagine la punta e i versi +X, +Y, +Z (per le frecce disegnate dopo)
    pr = lambda v: list(world_to_camera_view(sc, cam, Vector(v))[:2])
    meta[nome] = {"larghezza_mm": larg, "punta": pr((0, 0, 0)),
                  "assi": {k: pr(v) for k, v in {"X": (10, 0, 0), "Y": (0, 10, 0), "Z": (0, 0, 10)}.items()}}
    piano.hide_render = abs(d.z) > 0.99            # da sotto il piano coprirebbe tutto
    for con, vis in (("cad", True), ("scatole", False)):
        c_box.hide_render = vis
        sc.render.filepath = os.path.join(dest, f"{nome}_{con}.png")
        bpy.ops.render.render(write_still=True)
        print("render:", sc.render.filepath)
c_box.hide_render = False; piano.hide_render = False
import json
json.dump(meta, open(os.path.join(dest, "viste.json"), "w"), indent=1)

if STAMPANTE and os.path.exists(STAMPANTE):
    c_all, _ = importa(STAMPANTE, "Stampante intera (nascosta)")
    for o in c_all.objects:
        if o.type == "MESH":
            o.data.materials.clear(); o.data.materials.append(grigio)
    c_all.hide_render = True                      # importata dopo i render: solo per il .blend
    bpy.context.view_layer.layer_collection.children[c_all.name].hide_viewport = True


# unita' in mm SOLO ora: impostate prima, l'import glTF e gli operatori scalano tutto di 1000
sc.unit_settings.system = "METRIC"
sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = "MILLIMETERS"

# file .blend pronto da aprire: vista dalla camera "iso", unita' in mm
cam.location = Vector((0, 0, 30)) + Vector((1, -1.3, 0.8)).normalized() * 600
cam.rotation_euler = (-Vector((1, -1.3, 0.8))).to_track_quat("-Z", "Y").to_euler()
cam_data.ortho_scale = 130
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(CART, f"{ID}.blend"))
print("salvato:", os.path.join(CART, f"{ID}.blend"))
