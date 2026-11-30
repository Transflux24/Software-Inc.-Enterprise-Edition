"""Build the Product Art poster textures, Blender drafts, and picker icons."""

from pathlib import Path
import sys


sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from build_game_art import build_poster_collection, build_poster_textures


POSTERS = (
    ("Operating System", "Product_Art_Operating_System", (640, 960)),
    ("Office Suite", "Product_Art_Office_Suite", (640, 960)),
    ("Graphics Editor", "Product_Art_Graphics_Editor", (640, 480)),
    ("Audio Workstation", "Product_Art_Audio_Workstation", (640, 480)),
    ("Database Software", "Product_Art_Database_Software", (640, 480)),
    ("Backup Utility", "Product_Art_Backup_Utility", (640, 960)),
    ("Video Editor", "Product_Art_Video_Editor", (640, 480)),
    ("Web Publishing", "Product_Art_Web_Publishing", (640, 960)),
    ("Endpoint Security", "Product_Art_Endpoint_Security", (640, 960)),
    ("Development Environment", "Product_Art_Development_Environment", (640, 480)),
    ("Network Utilities", "Product_Art_Network_Utilities", (640, 480)),
    ("Accounting Software", "Product_Art_Accounting_Software", (640, 960)),
    ("Web Browser", "Product_Art_Web_Browser", (640, 480)),
    ("Virtualization Software", "Product_Art_Virtualization_Software", (640, 960)),
    ("Version Control Software", "Product_Art_Version_Control_Software", (640, 480)),
    ("Programming Language", "Product_Art_Programming_Language", (640, 960)),
    ("Software Testing", "Product_Art_Software_Testing", (640, 960)),
    ("Contact Management Software", "Product_Art_Contact_Management_Software", (640, 480)),
    ("Logistics Software", "Product_Art_Logistics_Software", (640, 480)),
    ("Inventory Software", "Product_Art_Inventory_Software", (640, 960)),
    ("Business Reporting Software", "Product_Art_Business_Reporting_Software", (640, 480)),
    ("Build Automation", "Product_Art_Build_Automation", (640, 480)),
    ("Framework SDK", "Product_Art_Framework_SDK", (640, 960)),
    ("Web Hosting", "Product_Art_Web_Hosting", (640, 960)),
    ("3D Editor", "Product_Art_3D_Editor", (640, 480)),
    ("Game Engine", "Product_Art_Game_Engine", (640, 480)),
    ("Email Client", "Product_Art_Email_Client", (640, 960)),
    ("Mapping Software", "Product_Art_Mapping_Software", (640, 480)),
    ("Desktop Publishing", "Product_Art_Desktop_Publishing", (640, 960)),
    ("File Compression", "Product_Art_File_Compression", (640, 960)),
)


if __name__ == "__main__":
    if "--textures" in sys.argv:
        build_poster_textures(POSTERS, "Product Art")
    else:
        build_poster_collection(POSTERS, "Product Art Drafts.blend", export_meshes=False)
