"""Build the two reception coat-rack styles and their picker icons with Blender 4.2."""

from math import cos, pi, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import PACKAGES, SOURCE, box, disc, drafts, export_prop, tube


def turned_post(group):
    profile = (
        (.048, .068), (.050, .080), (.040, .105), (.036, .152),
        (.031, .37), (.026, .78), (.023, 1.22), (.027, 1.40),
        (.035, 1.45), (.035, 1.50), (.025, 1.528), (.013, 1.544),
    )
    angles = tuple(2 * pi * i / 20 for i in range(20))
    rings = [[(radius * cos(a), radius * sin(a), z) for a in angles] for radius, z in profile]
    post = drafts.loft(group, "Turned tapered walnut post", rings, "Body")
    for face in post.data.polygons:
        face.use_smooth = len(face.vertices) == 4


def turned_wood_hall_stand(group):
    disc(group, "Rubber sole", (0, 0, .008), .197, .016, "Black", sides=28)
    disc(group, "Weighted brass base rim", (0, 0, .023), .216, .025, "Trim", sides=28)
    disc(group, "Walnut base cap", (0, 0, .048), .207, .032, "Body", sides=28)
    disc(group, "Post ferrule", (0, 0, .075), .058, .040, "Trim", sides=20)
    turned_post(group)
    for index, angle in enumerate((pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)):
        height = 1.24 if index % 2 else 1.43
        points = [(r * cos(angle), r * sin(angle), height + z) for r, z in
                  ((.022, 0), (.091, -.014), (.144, -.006), (.174, .025), (.186, .076))]
        tube(group, "Upturned brass coat hook", points, .014, "Trim", 2)
        disc(group, "Hook end button", points[-1], .020, .018, "Trim", sides=16)


def steel_segment(group, name, start, end, width, thickness, material):
    origin, tip = Vector(start), Vector(end)
    axis = tip - origin
    box(group, name, (origin + tip) / 2, (width, thickness, axis.length + .007), material,
        .002, axis.to_track_quat('Z', 'Y').to_euler())


def folded_steel_coat_stand(group):
    box(group, "Rubber sole", (0, 0, .009), (.392, .337, .018), "Black", .008)
    box(group, "Rectangular steel base plate", (0, 0, .027), (.436, .381, .029), "Trim", .009)
    box(group, "Folded plinth cap", (0, 0, .047), (.405, .351, .017), "Body", .006)
    for x, y, height, side in ((-.055, -.033, 1.40, -1), (.050, .041, 1.53, 1)):
        bend = (x, y, height - .11)
        tip = (x + side * .123, y, height + .046)
        steel_segment(group, "Folded upright", (x, y, .052), bend, .074, .035, "Body")
        steel_segment(group, "Angled top hook", bend, tip, .074, .035, "Body")
        hook_height = height - .33
        elbow = (x + side * .118, y, hook_height + .019)
        steel_segment(group, "Folded side hook", (x, y, hook_height), elbow, .048, .033, "Body")
        steel_segment(group, "Upturned side hook end", elbow,
                      (elbow[0] + side * .021, y, elbow[2] + .066), .048, .033, "Body")
        box(group, "Upright plinth socket", (x, y, .065), (.091, .057, .025), "Trim", .006)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    styles = (
        ("Turned-Wood Hall Stand", turned_wood_hall_stand, "765039", "A5926B"),
        ("Folded-Steel Coat Stand", folded_steel_coat_stand, "4E5B68", "E8E6DB"),
    )
    with TemporaryDirectory(prefix="siee-reception-coat-racks-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, body, trim in styles:
            _, vertices = export_prop(PACKAGES["Staff"], title, model, body, trim, 1.85,
                                      (.80, -3.6, 1.20), (0, 0, .81))
            assert all(abs(x) <= .23 and 0 <= y <= 1.64 and abs(z) <= .23
                       for x, y, z in vertices), title
    bpy.context.window.scene = bpy.data.scenes[styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Reception Coat Rack Drafts.blend"))


if __name__ == "__main__":
    build()
