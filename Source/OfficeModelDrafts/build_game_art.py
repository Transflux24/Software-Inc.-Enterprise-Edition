"""Build the Game Art poster textures, shared frames, and style thumbnails."""

from pathlib import Path
import sys


SOURCE = Path(__file__).resolve().parent
POSTERS = (
    ("Cloudvault Leap", "Game_Art_Cloudvault_Leap", (640, 480)),
    ("Apex in the Rain", "Game_Art_Apex_in_the_Rain", (640, 960)),
    ("Lantern Pass", "Game_Art_Lantern_Pass", (640, 960)),
    ("Riverline Command", "Game_Art_Riverline_Command", (640, 480)),
    ("Platform Junction", "Game_Art_Platform_Junction", (640, 480)),
    ("Redshift Salvage", "Game_Art_Redshift_Salvage", (640, 960)),
    ("After Hours Maze", "Game_Art_After_Hours_Maze", (640, 480)),
    ("Fruit Crate Drop", "Game_Art_Fruit_Crate_Drop", (640, 960)),
    ("Comet Convoy", "Game_Art_Comet_Convoy", (640, 960)),
    ("Midnight Marquee", "Game_Art_Midnight_Marquee", (640, 480)),
    ("Foundry Hop", "Game_Art_Foundry_Hop", (640, 960)),
    ("Tidemark Dash", "Game_Art_Tidemark_Dash", (640, 480)),
    ("Crown and Compass", "Game_Art_Crown_and_Compass", (640, 960)),
    ("Passage of Banners", "Game_Art_Passage_of_Banners", (640, 480)),
    ("Moon Basin", "Game_Art_Moon_Basin", (640, 960)),
    ("Borough Works", "Game_Art_Borough_Works", (640, 480)),
    ("Harbor Ledger", "Game_Art_Harbor_Ledger", (640, 480)),
    ("Glasshouse Seasons", "Game_Art_Glasshouse_Seasons", (640, 960)),
    ("Sunken Archive", "Game_Art_Sunken_Archive", (640, 960)),
    ("Circuit Quarter", "Game_Art_Circuit_Quarter", (640, 480)),
    ("Ember Caravan", "Game_Art_Ember_Caravan", (640, 480)),
    ("Pendulum Estate", "Game_Art_Pendulum_Estate", (640, 960)),
    ("Jade Orrery", "Game_Art_Jade_Orrery", (640, 960)),
    ("Northbound Survey", "Game_Art_Northbound_Survey", (640, 480)),
)


def build_poster_textures(posters, artwork_folder):
    from PIL import Image, ImageOps

    artwork = SOURCE / "Artwork" / artwork_folder
    textures = SOURCE.parent / "Furniture" / "Enterprise Edition Office" / "Textures"
    for _, filename, size in posters:
        with Image.open(artwork / (filename + "_Glyphs.png")) as source:
            ImageOps.fit(source.convert("RGB"), size, method=Image.Resampling.LANCZOS).save(
                textures / (filename + ".png")
            )


def build_poster_collection(posters, blend_filename, export_meshes=True):
    sys.path.insert(0, str(SOURCE))
    sys.dont_write_bytecode = True
    from build_office_wall_art import art_face, build_art_collection, picture_frame

    def landscape(group, filename):
        picture_frame(group, .548, .420, .508, .381, "Charcoal metal")
        art_face(group, .512, .384, -.135, filename)

    def portrait(group, filename):
        picture_frame(group, .324, .468, .284, .426, "Charcoal metal")
        art_face(group, .288, .432, -.135, filename)

    styles = []
    for title, filename, (width, height) in posters:
        if height > width:
            model, frame_height, mesh_prefix = portrait, .468, "Game_Art_Portrait"
        else:
            model, frame_height, mesh_prefix = landscape, .420, "Game_Art_Landscape"
        styles.append((title, filename, model, frame_height, mesh_prefix if export_meshes else None))
    build_art_collection(styles, blend_filename)


if __name__ == "__main__":
    if "--textures" in sys.argv:
        build_poster_textures(POSTERS, "Game Art")
    else:
        build_poster_collection(POSTERS, "Game Art Drafts.blend")
