"""Build the Office Wall Art frames, picture meshes, and icons in Blender."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


def rectangle(width, height, depth):
    x, z = width / 2, height / 2
    return [(-x, depth, -z), (x, depth, -z), (x, depth, z), (-x, depth, z)]


def picture_frame(group, width, height, opening_width, opening_height, material):
    drafts.box(group, "Flush backing panel", (0, -.099, 0),
               (width - .010, .012, height - .010), "Graphite detail", .002)
    drafts.loft(group, "Continuous beveled frame", [
        rectangle(width - .006, height - .006, -.101),
        rectangle(width, height, -.109),
        rectangle(width, height, -.139),
        rectangle(width - .006, height - .006, -.143),
        rectangle(opening_width, opening_height, -.143),
        rectangle(opening_width, opening_height, -.132),
    ], material, cap_start=False, cap_end=False)


def art_face(group, width, height, depth, filename):
    obj = drafts.mesh_object(group, "Printed surface", rectangle(width, height, depth),
                             [(0, 1, 2, 3)], "Paper")
    layer = obj.data.uv_layers.new(name="Artwork UV")
    for uv, position in zip(layer.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.uv = position
    obj["export_part"] = "screen"
    material = bpy.data.materials.new("Ink on paper")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = .82
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(PACKAGE / "Textures" / (filename + ".png")), check_existing=True)
    texture.image.pack()
    material.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    obj.data.materials[0] = material


def geometric_frame(group, filename):
    picture_frame(group, .572, .472, .528, .426, "Charcoal metal")
    art_face(group, .532, .430, -.136, filename)


def architectural_frame(group, filename):
    picture_frame(group, .575, .474, .530, .424, "Brushed aluminum")
    art_face(group, .534, .428, -.135, filename)


def city_photo_frame(group, filename):
    picture_frame(group, .570, .480, .516, .431, "Charcoal metal")
    drafts.loft(group, "Beveled ivory window mat", [
        rectangle(.521, .436, -.134),
        rectangle(.373, .373, -.134),
        rectangle(.369, .369, -.132),
    ], "Paper", cap_start=False, cap_end=False)
    art_face(group, .375, .375, -.1315, filename)


def botanical_frame(group, filename):
    picture_frame(group, .366, .482, .328, .444, "Oak face")
    drafts.loft(group, "Beveled cream window mat", [
        rectangle(.332, .448, -.134),
        rectangle(.272, .408, -.134),
        rectangle(.266, .399, -.132),
    ], "Paper", cap_start=False, cap_end=False)
    art_face(group, .272, .408, -.1315, filename)


def landscape_frame(group, filename):
    picture_frame(group, .578, .452, .508, .381, "Oak edge")
    drafts.loft(group, "Inset timber lip", [
        rectangle(.518, .391, -.1434),
        rectangle(.508, .381, -.140),
        rectangle(.508, .381, -.135),
    ], "Oak face", cap_start=False, cap_end=False)
    art_face(group, .512, .384, -.134, filename)


def build_art_collection(styles, blend_filename):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()
    with TemporaryDirectory(prefix="siee-office-art-") as directory:
        drafts.EXPORTS = Path(directory)
        exported = set()
        for title, filename, model, height, mesh_prefix in styles:
            scene, group = drafts.create_asset(title, filename, lambda group: model(group, filename))
            if mesh_prefix is not None and mesh_prefix not in exported:
                for part, suffix in ((None, "Frame"), ("screen", "Print")):
                    mesh_name = mesh_prefix + "_" + suffix
                    drafts.export_asset(scene, group, mesh_name, part, bottom_height=-height / 2)
                    mesh = drafts.EXPORTS / (mesh_name + ".obj")
                    (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh, palette=part is None), encoding="utf-8")
                exported.add(mesh_prefix)

            drafts.studio(scene, (0, -.119, 0), (.32, -2.6, .14), .665, (128, 128))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            icon = filename + ".png"
            scene.render.filepath = str(PACKAGE / "Icons" / icon)
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + icon

        bpy.context.window.scene = bpy.data.scenes[styles[0][0]]
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / blend_filename))


def build():
    artwork = (
        ("Geometric Screen Print", geometric_frame, .472),
        ("Architectural Line Study", architectural_frame, .474),
        ("Black-and-White City Photo", city_photo_frame, .480),
        ("Botanical Plate", botanical_frame, .482),
        ("Misty Hills Landscape", landscape_frame, .452),
    )
    styles = []
    for title, model, height in artwork:
        filename = title.replace("-", " ").replace(" ", "_")
        styles.append((title, filename, model, height, filename))
    build_art_collection(styles, "Office Wall Art Drafts.blend")


if __name__ == "__main__":
    build()
