"""Re-embed viewer source online while retaining the exact offline CAD snapshot."""
import json
from pathlib import Path

def refresh():
    lib = Path("source")
    file = Path("docs/index.html")
    offline = Path("docs/offline.html")
    if not offline.exists():
        offline.write_bytes(file.read_bytes())
    # Online viewer reads the original embedded CAD JSON without executing it.
    template = (lib/"template").read_text().replace("VIEWER_HARDWARE_JS", (lib/"viewer_hardware.js").read_text())
    template = template.replace("<script>\nconst geom=DESIGN_DATA;", """<script type="module">
const cv=document.getElementById('cv'),val=document.getElementById('val'),ang=document.getElementById('ang'),mode=document.getElementById('mode'),foil=document.getElementById('foil');
const source = await fetch('./offline.html').then(r=>{if(!r.ok)throw Error('Unable to load model');return r.text()});
const parse = name => JSON.parse(source.split('const '+name+'=')[1].split(name==='geom'?'; const [origin,endpoint]':',ctx=cv.getContext')[0]);
const geom=parse('geom');""").replace("const parts=MESH_DATA,ctx","const parts=parse('parts'),ctx")
    # Inline event controls need named functions in global scope.
    template=template.replace("draw();syncProp();\n</script>","Object.assign(window,{view,toggleProp,toggleExplode,toggleLids,togglePan,saveView,draw});\nObject.defineProperties(window,{kitOn:{get:()=>kitOn,set:x=>kitOn=x},exp:{get:()=>exp,set:x=>exp=x},explosion:{get:()=>explosion,set:x=>explosion=x},mountView:{get:()=>mountView,set:x=>mountView=x},detail:{get:()=>detail,set:x=>detail=x},az:{get:()=>az,set:x=>az=x},el:{get:()=>el,set:x=>el=x},zoom:{get:()=>zoom,set:x=>zoom=x},panX:{get:()=>panX,set:x=>panX=x},panY:{get:()=>panY,set:x=>panY=x},pinsOn:{get:()=>pinsOn,set:x=>pinsOn=x},lift:{get:()=>lift},lid:{get:()=>lid},frameRequest:{get:()=>frameRequest},propAngle:{get:()=>propAngle}});draw();syncProp();\n</script>")
    file.write_text(template)
if __name__ == "__main__":
    refresh()
