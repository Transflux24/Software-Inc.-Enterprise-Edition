"""Sync Blender OBJ exports to the office furniture package."""

from pathlib import Path
from shutil import copyfile


DRAFTS = Path(__file__).resolve().parent
PACKAGE = DRAFTS.parent / "Furniture" / "Enterprise Edition Office"
STARTER_STYLES = ("Compact_All_In_One", "Upright_Desktop", "Boxy_Terminal", "Horizontal_Office_PC", "Keyboard_Wedge")
NINETIES_STYLES = ("Beige_Minitower_90s", "Graphite_Workstation_90s", "Aqua_All_In_One_90s")
LAPTOP_1995_STYLES = ("Business_Notebook_1995", "Trackball_Portable_1995", "Clamshell_Laptop_1995")
LAPTOP_2000_STYLES = ("Widescreen_Laptop_2000", "Compact_Netbook_2000", "Silver_Wedge_Laptop_2000")
LAPTOP_RGB_STYLES = ("Business_Ultrabook_RGB", "Rear_Vent_Workstation_RGB", "Flat_Aluminum_Pro_RGB")
LAPTOP_2030_STYLES = ("Tall_Screen_Ultrathin_2030", "Kickstand_Convertible_2030")
TOWER_2000_STYLES = ("Slim_Tower_2000", "Black_Workstation_2000", "Beige_Bay_Tower_2000", "Aluminum_Tower_2000")
TOWER_RGB_STYLES = (
    "Solid_Front_Tower_RGB", "Low_Cube_Tower_RGB", "Showcase_Tower_RGB", "Angular_Tower_RGB", "Perforated_Tower_RGB",
)
TOWER_2030_STYLES = ("Low_Aluminum_Desktop_2030", "Slim_Upright_2030", "Sculpted_Workstation_2030")
MONITOR_2000_STYLES = ("Flat_CRT_2000", "Aluminum_LCD_2000", "Portrait_LCD_2000", "Silver_Portrait_LCD_Pair_2000")
MONITOR_RGB_STYLES = ("Curved_Ultrawide_RGB", "Silver_Reference_RGB", "Hooded_Studio_RGB", "Dual_Widescreens_RGB")
MONITOR_2030_STYLES = ("Stacked_Display_2030", "Arm_Widescreen_2030", "Low_Twin_Foot_Display_2030")
KEYBOARD_2000_STYLES = ("Ergonomic_Keyboard_2000", "Aluminum_Keyboard_2000", "Compact_Keyboard_2000")
KEYBOARD_RGB_STYLES = ("Full_Size_Mechanical_RGB", "Two_Piece_Split_RGB", "Compact_65_Mechanical_RGB")
KEYBOARD_2030_STYLES = ("Shortcut_Strip_Keyboard_2030", "Left_Control_Deck_2030", "Ergonomic_Keyboard_2030")
MOUSE_2000_STYLES = ("Trackball_2000", "Vertical_Mouse_2000", "Oval_Mouse_2000")
MOUSE_RGB_STYLES = ("Honeycomb_Mouse_RGB", "Aluminum_Trackpad_RGB", "MMO_Mouse_RGB")
MOUSE_2030_STYLES = ("Low_Wedge_Mouse_2030", "Thumb_Trackball_2030", "Round_Puck_Mouse_2030")
ACCESSORY_ICONS = (
    "Illuminated_Tracing_Board", "Padded_Studio_Headphones", "Graphing_Calculator", "Desktop_Digitizer",
    "Stacked_In_Out_Tray",
    "Multiline_LCD_Phone", "Compact_Pen_Tablet",
    "Flip_Cover_Scientific_Calculator", "Upright_File_Sorter",
    "Wired_Headphones_On_Stand",
    "Call_Center_Handset", "Tilted_Pen_Display",
    "Programmable_Numeric_Pad", "Desktop_Task_Display",
    "Folding_Wired_Headphones",
    "Conference_Speakerphone", "Studio_Pen_Display",
    "Round_Key_Desktop_Calculator", "Desktop_Kanban_Board",
    "Wireless_Headphones_With_Charging_Cradle",
    "Desktop_Communications_Hub", "Ultrathin_Pen_Display",
    "Thumbwheel_Calculator", "E_Paper_Task_Rail",
    "Wireless_Earbuds_With_Charging_Case",
)
ASSETS = (
    "Early_Terminal",
    "Early_Terminal_CRT",
    "Early_Terminal_Indicator",
    *STARTER_STYLES,
    "Pedestal_Desk",
    "Bench_Desk",
    "Tower_2000",
    "Tower_2000_Indicator",
    *TOWER_2000_STYLES,
    *(style + "_Indicator" for style in TOWER_2000_STYLES),
    "Monitor_2000",
    "Monitor_2000_Display",
    "Monitor_2000_Panel",
    *(style + suffix for style in MONITOR_2000_STYLES for suffix in ("", "_Panel", "_Display")),
    "Keyboard_2000",
    *KEYBOARD_2000_STYLES,
    "Mouse_2000",
    *MOUSE_2000_STYLES,
    "Oval_Mouse_2000_Rim",
    "Computer_90s",
    "Computer_90s_CRT",
    "Computer_90s_Indicator",
    "Computer_90s_Empty_Shell",
    *NINETIES_STYLES,
    "Aqua_All_In_One_90s_Shell",
    *(style + suffix for style in LAPTOP_1995_STYLES for suffix in ("", "_Light")),
    "Laptop_LCD_1995_Panel",
    "Clamshell_Laptop_1995_Trim",
    *(style + suffix for style in LAPTOP_2000_STYLES for suffix in ("", "_Light", "_Panel")),
    *(style + suffix for style in LAPTOP_RGB_STYLES for suffix in ("", "_Light", "_Panel")),
    *(style + suffix for style in LAPTOP_2030_STYLES for suffix in ("", "_Light", "_Panel")),
    "Tower_RGB",
    "Tower_RGB_Lights",
    *(style + suffix for style in TOWER_RGB_STYLES for suffix in ("", "_Lights")),
    "Showcase_Tower_RGB_Glass",
    *(style + suffix for style in TOWER_2030_STYLES for suffix in ("", "_Light")),
    "Monitor_RGB",
    "Monitor_RGB_Display",
    "Monitor_RGB_Panel",
    *(style + suffix for style in MONITOR_RGB_STYLES for suffix in ("", "_Panel", "_Display")),
    "Dual_Widescreens_RGB_Upper",
    "Silver_Portrait_LCD_Pair_2000_Upper",
    *(style + suffix for style in MONITOR_2030_STYLES for suffix in ("", "_Panel", "_Display")),
    "Stacked_Display_2030_Upper",
    "Keyboard_RGB",
    "Keyboard_RGB_Light",
    *(style + suffix for style in KEYBOARD_RGB_STYLES for suffix in ("", "_Light")),
    *(style + suffix for style in KEYBOARD_2030_STYLES for suffix in ("", "_Light")),
    "Mouse_RGB",
    "Mouse_RGB_Light",
    *(style + suffix for style in MOUSE_RGB_STYLES for suffix in ("", "_Light")),
    *(style + suffix for style in MOUSE_2030_STYLES for suffix in ("", "_Light")),
    "Rotary_Phone",
    "Pushbutton_Phone",
    "Printing_Calculator",
    "Pocket_Calculator",
    "Wire_Inbox",
    *ACCESSORY_ICONS,
    "Illuminated_Tracing_Board_Light",
    "Tilted_Pen_Display_Light",
    "Desktop_Task_Display_Light",
    "Studio_Pen_Display_Light",
    "Wireless_Headphones_With_Charging_Cradle_Light",
    "Desktop_Communications_Hub_Light", "Ultrathin_Pen_Display_Light",
    "Wireless_Earbuds_With_Charging_Case_Light",
)


def game_obj(source, palette=True):
    geometry = []
    texture_coordinates = {}
    uv_indices = [None]
    faces = []

    for line in source.read_text(encoding="utf-8").splitlines():
        tag, _, value = line.partition(" ")
        if tag == "o":
            geometry.append(line)
        elif tag in ("v", "vn"):
            x, y, z = value.split()
            geometry.append(f"{tag} {-float(x):.6f} {y} {z}")
        elif tag == "vt":
            u, v = map(float, value.split())
            if palette:
                # Palette meshes sample the center of one solid swatch per face.
                u, v = (int(u * 8) + 0.5) / 8, (int(v * 8) + 0.5) / 8
            uv_indices.append(texture_coordinates.setdefault((u, v), len(texture_coordinates) + 1))
        elif tag == "f":
            corners = []
            # Unity uses the opposite handedness. Reverse winding after reflecting X.
            for corner in reversed(value.split()):
                vertex, uv, normal = corner.split("/")
                corners.append(f"{vertex}/{uv_indices[int(uv)]}/{normal}")
            faces.append("f " + " ".join(corners))

    uvs = [f"vt {u:.6f} {v:.6f}" for u, v in texture_coordinates]
    return "\n".join([*geometry, *uvs, *faces, ""])


if __name__ == "__main__":
    for asset in ASSETS:
        filename = asset + ".obj"
        obj = game_obj(DRAFTS / "Exports" / filename, palette=not asset.endswith(("_CRT", "_Panel", "_Upper")))
        (PACKAGE / "Models" / filename).write_text(obj, encoding="utf-8")
    for texture in ("OfficeDraftPalette.png", "OfficePaintPalette.png", "OfficePaintExtra.png",
                    "TerminalPhosphor.png", "Desktop90s.png",
                    "Desktop2000.png", "DesktopPortrait2000.png", "PortraitBuildQueue2000.png",
                    "DesktopRGB.png", "DesktopStacked2030.png"):
        copyfile(DRAFTS / "Exports" / texture, PACKAGE / "Textures" / texture)
    for style in (*STARTER_STYLES, *NINETIES_STYLES, *LAPTOP_1995_STYLES, *LAPTOP_2000_STYLES, *LAPTOP_RGB_STYLES,
                  *LAPTOP_2030_STYLES,
                  *TOWER_2000_STYLES, *TOWER_RGB_STYLES, *TOWER_2030_STYLES,
                  *MONITOR_2000_STYLES, *MONITOR_RGB_STYLES, *MONITOR_2030_STYLES, *KEYBOARD_2000_STYLES, *KEYBOARD_RGB_STYLES,
                  *KEYBOARD_2030_STYLES, *MOUSE_2000_STYLES, *MOUSE_RGB_STYLES, *MOUSE_2030_STYLES, *ACCESSORY_ICONS):
        icon = style + ".png"
        copyfile(DRAFTS / "Exports" / icon, PACKAGE / "Icons" / icon)
