"""Build the powder-coated rooftop furniture and stainless grill island."""

from math import cos, pi, sin, sqrt
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import PACKAGES, SOURCE, box, disc, drafts, export_prop, tube


def folded_steel_bench(group):
    box(group, "Formed seat pan", (0, .007, .425), (1.446, .425, .036), "Body", .014)
    box(group, "Turned-under front return", (0, -.198, .404), (1.429, .034, .053), "Body", .013)
    box(group, "Brake-formed back panel", (0, .224, .670), (1.435, .038, .304), "Body", .015, (-.17, 0, 0))
    for z, y in ((.801, .247), (.551, .202)):
        box(group, "Rolled back edge", (0, y, z), (1.437, .044, .039), "Body", .012)
    for x in (-.648, .648):
        tube(group, "Open sled frame", [
            (x, -.169, .412), (x, -.184, .092), (x, -.156, .038), (x, .173, .038),
            (x, .219, .071), (x, .202, .431), (x, .252, .775),
        ], .026, "Trim", 1)
        box(group, "Floor mounting flange", (x, -.131, .014), (.111, .117, .028), "Trim", .009)
        box(group, "Floor mounting flange", (x, .151, .014), (.111, .117, .028), "Trim", .009)
        tube(group, "Rounded armrail", [
            (x, -.123, .418), (x, -.148, .603), (x, -.125, .632), (x, .151, .632), (x, .220, .600),
        ], .021, "Trim", 2)
        for z, y in ((.572, .195), (.738, .224)):
            disc(group, "Flush stainless screw", (x, y, z), .012, .006, "Steel", angle=pi / 2, sides=10)
    box(group, "Seat stiffener", (0, .094, .392), (1.308, .080, .037), "Trim", .006)


def perforated_sheet(group, name, columns, rows, step, radius, position, angle=0):
    perimeter = [(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)]
    vertices, faces, indices = [], [], {}

    def vertex(x, y):
        point = (round(x, 5), round(y, 5), 0)
        if point not in indices:
            indices[point] = len(vertices)
            vertices.append(point)
        return indices[point]

    for col in range(columns):
        for row in range(rows):
            x, y = (col - (columns - 1) / 2) * step[0], (row - (rows - 1) / 2) * step[1]
            edge = [vertex(x + dx * step[0] / 2, y + dy * step[1] / 2) for dx, dy in perimeter]
            hole = [vertex(x + dx * radius / sqrt(dx * dx + dy * dy),
                           y + dy * radius / sqrt(dx * dx + dy * dy)) for dx, dy in perimeter]
            for index in range(8):
                after = (index + 1) % 8
                faces.append((edge[index], edge[after], hole[after], hole[index]))
    sheet = drafts.mesh_object(group, name, vertices, faces, "Body", position, (angle, 0, 0))
    gauge = sheet.modifiers.new("Sheet metal and punched edges", "SOLIDIFY")
    gauge.thickness = .010
    gauge.offset = -.8


def perforated_cafe_chair(group):
    perforated_sheet(group, "Punched steel seat", 6, 5, (.063, .061), .016, (0, -.004, .389))
    perforated_sheet(group, "Punched steel back", 6, 4, (.063, .058), .016, (0, .164, .558), 1.40)
    for x in (-.183, .183):
        tube(group, "Galvanized chair side", [
            (x, -.173, .017), (x, -.132, .352), (x, -.119, .376), (x, .126, .376),
            (x, .148, .399), (x, .186, .667),
        ], .017, "Trim", 1)
        tube(group, "Raked rear leg", [(x, .188, .017), (x, .132, .368)], .017, "Trim", 1)
        for y in (-.173, .188):
            disc(group, "Nonmarking chair glide", (x, y, .012), .022, .024, "Black", sides=12)
    box(group, "Rolled seat front", (0, -.154, .385), (.407, .030, .027), "Body", .010)
    box(group, "Rolled back cap", (0, .183, .671), (.412, .032, .028), "Body", .011)
    box(group, "Transverse seat support", (0, .095, .365), (.356, .038, .032), "Trim", .005)


def bistro_table(group):
    disc(group, "Weighted floor plate", (0, 0, .022), .268, .044, "Trim", sides=32)
    disc(group, "Beveled pedestal foot", (0, 0, .049), .219, .024, "Trim", sides=32)
    disc(group, "Tapered steel pedestal", (0, 0, .326), .062, .552, "Trim", sides=20)
    disc(group, "Underside collar", (0, 0, .594), .143, .045, "Trim", sides=24)
    disc(group, "Rolled tabletop edge", (0, 0, .627), .396, .054, "Trim", sides=48)
    disc(group, "Powder-coated round top", (0, 0, .651), .387, .025, "Body", sides=48)
    disc(group, "Flush umbrella socket", (0, 0, .664), .023, .002, "Steel", sides=20)
    disc(group, "Socket insert", (0, 0, .6655), .013, .002, "Black", sides=16)


def square_metal_planter(group):
    def rim(width, z):
        cut = .026
        return [(-width + cut, -width, z), (width - cut, -width, z), (width, -width + cut, z), (width, width - cut, z),
                (width - cut, width, z), (-width + cut, width, z), (-width, width - cut, z), (-width, -width + cut, z)]

    box(group, "Recessed shadow plinth", (0, 0, .041), (.498, .498, .082), "Trim", .018)
    drafts.loft(group, "Folded square shell and turned lip",
                [rim(.282, .072), rim(.305, .620), rim(.301, .680), rim(.263, .680), rim(.257, .600)],
                "Body", cap_end=False)
    drafts.loft(group, "Recessed soil", [rim(.257, .594), rim(.259, .612)], "Black")
    for x in (-.25, .25):
        box(group, "Panel corner seam", (x, -.301, .564), (.006, .010, .161), "Trim", .002)

    rng = Random(163)
    for index in range(17):
        angle = index * 2.399963
        spread = rng.uniform(.12, .22)
        x, y = cos(angle), sin(angle)
        height = rng.uniform(.858, 1.16) + (.20 - spread) * 2.0
        tube(group, "Evergreen branch", [(x * .03, y * .03, .612), (x * spread * .70, y * spread * .70, height - .12),
             (x * spread, y * spread, height)], .004, "Trim", 1)
        for leaf in range(16):
            along = .43 + leaf * .036
            tip_angle = angle + rng.uniform(-1.53, 1.53)
            length = rng.uniform(.049, .115)
            dx, dy = cos(tip_angle), sin(tip_angle)
            sx, sy, sz = x * spread * along, y * spread * along, .614 + (height - .614) * along
            w = length * .31
            rise = rng.uniform(.006, .037)
            vertices = [(sx, sy, sz),
                (sx + dx * length * .48 - dy * w, sy + dy * length * .48 + dx * w, sz + rise * .50),
                (sx + dx * length, sy + dy * length, sz + rise),
                (sx + dx * length * .48 + dy * w, sy + dy * length * .48 - dx * w, sz + rise * .50),
                (sx + dx * length * .52, sy + dy * length * .52, sz + rise * .72 + .008)]
            part = drafts.mesh_object(group, "Evergreen leaf", vertices,
                [(4, 1, 0), (4, 2, 1), (4, 3, 2), (4, 0, 3)], "Board" if leaf % 5 else "Green")
            gauge = part.modifiers.new("Leaf thickness", "SOLIDIFY")
            gauge.thickness = .001


def stainless_grill_island(group):
    box(group, "Recessed island toe kick", (0, 0, .053), (1.586, .545, .106), "Black", .024)
    box(group, "Brushed stainless island cabinet", (0, .004, .434), (1.686, .648, .698), "Body", .029)
    box(group, "Recessed cabinet front", (0, -.326, .424), (1.617, .039, .601), "Trim", .013)
    for x, width in ((-.524, .526), (.020, .526), (.551, .497)):
        box(group, "Flush cabinet door", (x, -.351, .435), (width, .028, .552), "Body", .013)
        tube(group, "Brushed cabinet pull", [
            (x + .126, -.367, .609), (x + .119, -.389, .616),
            (x - .119, -.389, .616), (x - .126, -.367, .609),
        ], .010, "Trim", 2)

    box(group, "Squared stainless firebox", (-.204, .008, .862), (1.113, .657, .178), "Body", .027)
    box(group, "Grill control panel", (-.204, -.328, .854), (1.068, .059, .118), "Trim", .012)
    for x in (-.555, -.324, -.084, .145):
        disc(group, "Recessed control collar", (x, -.365, .852), .032, .014, "Steel", angle=pi / 2, sides=16)
        disc(group, "Matte burner dial", (x, -.380, .852), .027, .022, "Black", angle=pi / 2, sides=16)
        box(group, "Knob index", (x, -.392, .860), (.005, .002, .012), "Paper", .0006)

    box(group, "Dark cooking surface inset", (-.204, .010, .936), (.992, .503, .016), "Black", .016)
    for i in range(24):
        x = -.204 + (i - 11.5) * .040
        tube(group, "Stainless grate rail", [(x, -.230, .956), (x, .230, .956)], .007, "Steel")
    box(group, "Stainless prep ledge", (.594, .003, .950), (.510, .662, .034), "Body", .015)
    box(group, "Short prep backsplash", (.592, .292, .985), (.506, .042, .092), "Trim", .011)
    for x in (-.674, .266):
        box(group, "Square hood hinge", (x, .286, .990), (.076, .053, .077), "Trim", .012)
    box(group, "Raised flat stainless hood", (-.204, .297, 1.148), (1.099, .134, .355), "Body", .028, (pi / 16, 0, 0))
    box(group, "Inset hood liner", (-.204, .233, 1.149), (.995, .031, .272), "Trim", .018, (pi / 16, 0, 0))
    tube(group, "Squared hood pull", [(-.434, .322, 1.317), (-.423, .350, 1.370),
         (.013, .350, 1.370), (.026, .322, 1.317)], .015, "Steel", 2)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    outdoor_finish = ("78897D", "485658")
    with TemporaryDirectory(prefix="siee-rooftop-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, colors, size, bounds in (
            ("Folded-Steel Terrace Bench", folded_steel_bench, outdoor_finish, 1.74, (.784, .884, -.380, .221)),
            ("Perforated Cafe Chair", perforated_cafe_chair, outdoor_finish, .94, (.219, .712, -.250, .208)),
            ("Round Bistro Table", bistro_table, outdoor_finish, 1.03, (.404, .675, -.404, .404)),
            ("Square Metal Planter", square_metal_planter, ("56676A", "394548"), 1.31, (.335, 1.30, -.335, .335)),
            ("Stainless Grill Island", stainless_grill_island, ("B7C3C7", "596667"), 1.97, (.868, 1.42, -.428, .410)),
        ):
            _, vertices = export_prop(PACKAGES["Staff"], title, model, *colors, size)
            width, top, rear, front = bounds
            assert all(abs(x) <= width and 0 <= y <= top and rear <= z <= front for x, y, z in vertices), title
    bpy.context.window.scene = bpy.data.scenes["Folded-Steel Terrace Bench"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Rooftop Props Drafts.blend"))


if __name__ == "__main__":
    build()
