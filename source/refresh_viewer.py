"""Re-embed viewer source in the published offline HTML, retaining exact CAD meshes."""
import json
from pathlib import Path

def refresh():
    lib = Path("source")
    file = Path("docs/index.html")
    previous = file.read_text()
    geom = json.JSONDecoder().raw_decode(previous.split("const geom=",1)[1])[0]
    meshes = json.JSONDecoder().raw_decode(previous.split("const parts=",1)[1])[0]
    file.write_text((lib/"template").read_text()
        .replace("VIEWER_HARDWARE_JS", (lib/"viewer_hardware.js").read_text())
        .replace("MESH_DATA",json.dumps(meshes,separators=(",",":")))
        .replace("DESIGN_DATA",json.dumps(geom,separators=(",",":"))))

if __name__ == "__main__":
    refresh()
