"""Build the vanilla-tier server housings with Blender 4.2."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import WORKSTATIONS, game_obj


PALETTE = {
    "Ivory shell": ("CFC1A6", .72, 0),
    "Warm gray insert": ("8F836B", .76, 0),
    "Rack frame": ("545E64", .55, 0),
    "Tray fascia": ("39454D", .63, 0),
    "Grab handles": ("A98454", .62, 0),
    "Tray chassis": ("7A8588", .57, 0),
    "Recess": ("242A2B", .78, 0),
    "Status lens": ("7CAD80", .5, 0),
    "Labels": ("D2CDBD", .71, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
    "Parchment shell": ("C3B49A", .69, 0),
    "Satin nickel": ("A29D91", .49, 0),
    "Tower graphite": ("3D474A", .62, 0),
    "Tower gray trim": ("87928D", .61, 0),
    "Cabinet frame": ("ACB5B6", .53, 0),
    "Cabinet doors": ("46626A", .58, 0),
    "Cabinet latch": ("B38855", .53, 0),
    "Cabinet grille": ("343C3D", .69, 0),
    "Cabinet grille ribs": ("636E70", .60, 0),
    "Status amber": ("C49D58", .48, 0),
}
PAINT = {
    "Ivory shell": "FF0000",
    "Rack frame": "FF0000",
    "Tray fascia": "00FF00",
    "Grab handles": "0000FF",
    "Parchment shell": "FF0000",
    "Tower graphite": "FF0000",
    "Tower gray trim": "00FF00",
    "Cabinet frame": "FF0000",
    "Cabinet doors": "00FF00",
    "Cabinet latch": "0000FF",
}


def build_upright_server(group):
    box = drafts.box
    # Stay inside the stock tabletop collider. The narrow face and tall vent set it apart.
    box(group, "Upright housing", (0, .017, .161), (.245, .566, .281), "Ivory shell", .012)
    for x in (-.095, .095):
        box(group, "Rubber skid", (x, .021, .010), (.047, .543, .020), "Recess", .006)
    box(group, "Inset front panel", (0, -.268, .160), (.208, .025, .252), "Warm gray insert", .008)
    box(group, "Vent recess", (0, -.282, .112), (.166, .009, .134), "Recess", .004)
    for i in range(6):
        box(group, "Vertical intake fin", (-.067 + i * .027, -.288, .112),
            (.011, .008, .120), "Warm gray insert", .0015)
    box(group, "Drive surround", (0, -.285, .240), (.165, .012, .045), "Ivory shell", .003)
    box(group, "Drive slot", (-.007, -.292, .242), (.133, .003, .009), "Recess")
    box(group, "Eject button", (.068, -.294, .226), (.013, .005, .009), "Warm gray insert")
    box(group, "Power button", (-.067, -.284, .190), (.031, .008, .021), "Recess", .003)
    box(group, "Status lens", (.061, -.285, .189), (.020, .005, .008), "Status lens", .0015)
    for x in (-.078, .078):
        for i in range(4):
            box(group, "Top exhaust", (x, .115 + i * .034, .302), (.042, .010, .002), "Recess")
    box(group, "Rear service plate", (0, .301, .120), (.159, .006, .119), "Warm gray insert", .003)
    for x in (-.038, .037):
        box(group, "Rear connector", (x, .305, .127), (.042, .004, .023), "Recess")


def build_open_frame_rack(group):
    box = drafts.box
    for x in (-.312, .312):
        box(group, "Floor runner", (x, 0, .031), (.101, .841, .062), "Rack frame", .010)
        box(group, "Top side rail", (x, 0, 1.766), (.058, .780, .055), "Rack frame", .004)
        box(group, "Lower side brace", (x, 0, .224), (.045, .732, .047), "Rack frame", .003)
        for y in (-.345, .345):
            box(group, "Corner upright", (x, y, .909), (.057, .059, 1.703), "Rack frame", .004)
            for i in range(10):
                offset = -.031 if y < 0 else .031
                box(group, "Rail screw opening", (x, y + offset, .356 + i * .127),
                    (.015, .004, .015), "Recess")
    for y in (-.345, .345):
        box(group, "Top cross member", (0, y, 1.765), (.620, .056, .056), "Rack frame", .004)
        box(group, "Bottom cross member", (0, y, .117), (.620, .061, .077), "Rack frame", .004)

    for index, (z, height, depth) in enumerate((
        (.411, .192, .530), (.637, .139, .482), (.831, .153, .531),
        (1.041, .145, .454), (1.247, .177, .552), (1.526, .112, .380),
    )):
        box(group, f"Tray {index + 1} shell", (0, -.297 + depth / 2, z),
            (.502, depth, height - .016), "Tray chassis", .006)
        box(group, f"Tray {index + 1} face", (0, -.349, z), (.562, .101, height), "Tray fascia", .005)
        for x in (-.251, .251):
            for dz in (-.028, .028):
                box(group, "Handle mount", (x, -.408, z + dz), (.024, .032, .016), "Grab handles", .002)
            box(group, "Grab handle", (x, -.428, z), (.024, .019, .073), "Grab handles", .003)
        for bay in range(4 if index < 5 else 2):
            x = -.187 + bay * .072
            box(group, "Drive bay", (x, -.402, z + .009), (.063, .009, height * .42), "Recess", .002)
            box(group, "Drive latch", (x, -.408, z + .013), (.038, .006, .014), "Tray chassis", .001)
        box(group, "Inventory tab", (.151, -.402, z + .022), (.084, .006, .019), "Labels", .001)
        for x in (.133, .162, .191):
            box(group, "Link lens", (x, -.402, z - .022), (.009, .008, .008), "Status lens", .001)

        back = -.297 + depth
        box(group, "Rear connector bank", (.086, back, z), (.257, .015, .053), "Recess", .003)
        for x in (-.166, -.105):
            box(group, "Rear fan grille", (x, back + .005, z), (.047, .015, .047), "Recess", .004)
            for dz in (-.012, 0, .012):
                box(group, "Grille rib", (x, back + .015, z + dz), (.034, .006, .004), "Tray chassis")


def build_drive_tray_server(group):
    box = drafts.box
    box(group, "Folded steel enclosure", (0, .014, .246), (.546, .717, .444), "Parchment shell", .021)
    for x in (-.198, .198):
        box(group, "Desktop runner", (x, .020, .014), (.072, .667, .028), "Recess", .006)
    box(group, "Setback fascia", (0, -.347, .239), (.491, .036, .366), "Warm gray insert", .009)
    box(group, "Horizontal tray recess", (-.056, -.367, .257), (.354, .012, .264), "Recess", .006)
    for z in (.177, .257, .337):
        box(group, "Removable drive tray", (-.056, -.375, z), (.335, .023, .064), "Satin nickel", .004)
        for x in (-.154, .037):
            box(group, "Drive pull stand-off", (x, -.392, z), (.020, .016, .023), "Recess", .002)
        box(group, "Raised tray pull", (-.0585, -.401, z), (.215, .013, .020), "Warm gray insert", .003)
        box(group, "Drive activity lens", (.090, -.389, z), (.017, .004, .010), "Status lens", .001)
    box(group, "Power and activity strip", (.178, -.374, .253), (.097, .020, .274), "Recess", .005)
    box(group, "Activity label", (.178, -.386, .343), (.057, .004, .016), "Labels", .001)
    for z in (.268, .292, .313):
        box(group, "Activity lamp", (.168, -.386, z), (.020, .004, .010), "Status lens", .001)
    box(group, "Rocker switch", (.174, -.388, .168), (.039, .012, .036), "Warm gray insert", .004)
    for x in (-.267, .267):
        for i in range(6):
            box(group, "Side exhaust groove", (x, .095 + i * .029, .327), (.014, .009, .110), "Warm gray insert", .002)
    box(group, "Rear service panel", (0, .373, .223), (.458, .012, .275), "Satin nickel", .006)
    box(group, "Rear socket bank", (.095, .381, .222), (.203, .012, .076), "Recess", .003)
    for z in (.161, .190, .219, .248, .277):
        box(group, "Rear fan opening", (-.124, .381, z), (.111, .006, .011), "Recess", .002)


def build_louvered_tower_server(group):
    box = drafts.box
    box(group, "Floor tower chassis", (0, .024, .497), (.401, .681, .916), "Tower graphite", .021)
    for x in (-.158, .158):
        box(group, "Steel skid", (x, .022, .024), (.119, .697, .048), "Tower graphite", .008)
        box(group, "Raised bezel rail", (x * 1.18, -.326, .497), (.062, .100, .896), "Tower gray trim", .009)
    box(group, "Inset front bezel", (0, -.326, .496), (.325, .067, .847), "Tower graphite", .008)
    box(group, "Service module well", (0, -.362, .716), (.292, .015, .340), "Recess", .008)
    for i in range(4):
        z = .594 + i * .077
        box(group, "Drive module", (-.003, -.376, z), (.252, .028, .059), "Tower gray trim", .004)
        box(group, "Module latch", (-.088, -.393, z), (.059, .013, .025), "Recess", .003)
        box(group, "Module activity lens", (.088, -.392, z), (.019, .005, .011), "Status lens", .001)
    box(group, "Lower intake recess", (0, -.366, .287), (.289, .018, .316), "Recess", .008)
    for i in range(7):
        box(group, "Intake louver", (0, -.375, .168 + i * .039), (.250, .033, .019),
            "Tower gray trim", .002, rotation=(.18, 0, 0))
    box(group, "Badge", (-.076, -.365, .487), (.093, .011, .024), "Labels", .002)
    box(group, "Power switch", (.082, -.369, .487), (.034, .014, .025), "Recess", .003)
    for x in (-.203, .203):
        box(group, "Recessed service grip", (x, -.124, .788), (.008, .128, .044), "Recess", .003)
        box(group, "Service grip lip", (x, -.124, .807), (.013, .126, .012), "Tower gray trim", .002)
    box(group, "Rear socket block", (.057, .367, .289), (.219, .013, .143), "Tower gray trim", .003)
    for z in (.246, .286, .326):
        box(group, "Rear connector slot", (.043, .376, z), (.141, .009, .017), "Recess", .001)
    box(group, "Rear fan bay", (0, .367, .703), (.255, .010, .281), "Tower gray trim", .005)
    for i in range(6):
        box(group, "Rear fan slit", (0, .374, .612 + i * .036), (.190, .007, .014), "Recess", .002)


def build_dual_bay_server_cabinet(group):
    box = drafts.box
    box(group, "Continuous plinth", (0, 0, .041), (1.870, .884, .082), "Cabinet grille", .019)
    box(group, "Double-width cabinet shell", (0, .010, .915), (1.907, .863, 1.697), "Cabinet frame", .025)
    box(group, "Floating top cap", (0, .008, 1.766), (1.929, .884, .064), "Cabinet frame", .015)
    box(group, "Front door recess", (0, -.424, .919), (1.804, .032, 1.606), "Recess", .009)
    box(group, "Recessed center post", (0, -.443, .909), (.061, .026, 1.533), "Cabinet frame", .004)
    box(group, "Front toe-kick trim", (0, -.448, .135), (1.780, .033, .041), "Cabinet frame", .003)

    for x in (-.449, .449):
        box(group, "Full-height front door", (x, -.445, .931), (.820, .033, 1.502), "Cabinet doors", .014)
        grille_x = x * 1.075
        for z, height, count in ((1.12, .796, 16), (.453, .344, 7)):
            box(group, "Beveled grille surround", (grille_x, -.464, z), (.638, .021, height + .054),
                "Cabinet frame", .010)
            box(group, "Recessed vent field", (grille_x, -.476, z), (.598, .013, height), "Cabinet grille", .006)
            for i in range(count):
                slat = z + height * ((i + 0.5) / count - 0.5)
                box(group, "Pressed grille rib", (grille_x, -.483, slat), (.563, .008, .013),
                    "Cabinet grille ribs")
            for dx in (-.155, .155):
                box(group, "Grille spine", (grille_x + dx, -.485, z), (.012, .009, height - .028),
                    "Cabinet grille ribs")

        latch_x = x * .227
        box(group, "Door latch recess", (latch_x, -.467, .986), (.066, .016, .230), "Recess", .005)
        box(group, "Recessed door latch", (latch_x, -.476, 1.009), (.030, .013, .164),
            "Cabinet latch", .005)
        box(group, "Lock", (latch_x, -.475, .900), (.019, .005, .018), "Cabinet frame", .002)

        box(group, "Inset back access panel", (x, .443, .923), (.795, .024, 1.487), "Cabinet doors", .008)
        box(group, "Rear ventilation recess", (x, .457, 1.179), (.651, .012, .762), "Cabinet grille", .005)
        for i in range(12):
            box(group, "Rear grille rib", (x, .461, .846 + i * .061), (.611, .009, .017),
                "Cabinet grille ribs")
        box(group, "Power inlet surround", (x, .458, .387), (.184, .014, .136), "Recess", .003)
        box(group, "Rear recessed pull", (x, .459, .615), (.185, .013, .042), "Cabinet latch", .004)

    box(group, "Raised status strip", (0, -.479, 1.615), (.381, .026, .063), "Cabinet grille", .006)
    box(group, "Status label", (-.079, -.493, 1.615), (.149, .006, .018), "Labels", .001)
    for x, material in ((.026, "Status lens"), (.072, "Status lens"), (.119, "Status amber")):
        box(group, "Status window", (x, -.494, 1.614), (.021, .007, .016), material, .002)
    for x in (-.951, .951):
        box(group, "Side inset panel", (x, .018, .911), (.011, .705, 1.507), "Cabinet frame", .008)
        box(group, "Side panel seam", (x * 1.009, .338, .913), (.006, .009, 1.452),
            "Cabinet grille ribs")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    textures = WORKSTATIONS / "Textures"
    drafts.write_palette(textures / "ServerPaintPalette.png",
                         (PAINT.get(name, color) for name, (color, _, _) in PALETTE.items()))
    drafts.write_palette(textures / "ServerPaintExtra.png",
                         ("1E00FF" if name in PAINT else "1E0000" for name in PALETTE))

    styles = (
        ("Upright_Tabletop_Server", "Upright Tabletop Server",
         build_upright_server, .148, (1.1, -2.6, 1.8), .73),
        ("Open_Frame_Server_Rack", "Open-Frame Server Rack",
         build_open_frame_rack, .90, (2.1, -3.5, 1.4), 2.15),
        ("Drive_Tray_Server", "Drive-Tray Server",
         build_drive_tray_server, .231, (1.63, -3, 1.5), .99),
        ("Louvered_Tower_Server", "Louvered Tower Server",
         build_louvered_tower_server, .48, (1.52, -3.2, 1.45), 1.26),
        ("Dual_Bay_Server_Cabinet", "Dual-Bay Server Cabinet",
         build_dual_bay_server_cabinet, .886, (1.18, -3.6, 1.55), 2.59),
    )
    with TemporaryDirectory(prefix="siee-servers-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, model, height, view, width in styles:
            scene, group = drafts.create_asset(title, filename, model)
            drafts.export_asset(scene, group, filename)
            mesh = drafts.EXPORTS / (filename + ".obj")
            (WORKSTATIONS / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")

            drafts.studio(scene, (0, 0, height), view, width, (128, 128))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            fixtures = scene.collection.children[scene.name + " lighting"].objects
            for fixture in fixtures:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            scene.render.filepath = str(WORKSTATIONS / "Icons" / (filename + ".png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = f"//../Furniture/{WORKSTATIONS.name}/Icons/" + filename + ".png"

    bpy.context.window.scene = bpy.data.scenes["Dual-Bay Server Cabinet"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Server Drafts.blend"))


if __name__ == "__main__":
    build()
