import trimesh as tr, glob, zipfile, os, json, numpy as np, xml.etree.ElementTree as ET

os.makedirs("3MF", exist_ok=True)
S = tr.load("layout.glb").geometry


def write(name, d):
    a = []
    b = []
    for i, (n, m) in enumerate(d.items(), 1):
        v = "".join(
            '<vertex x="%.6f" y="%.6f" z="%.6f"/>' % tuple(q) for q in m.vertices
        )
        f = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(q) for q in m.faces)
        a.append(
            f'<object id="{i}" type="model" name="{n}"><mesh><vertices>{v}</vertices><triangles>{f}</triangles></mesh></object>'
        )
        b.append(f'<item objectid="{i}"/>')
    with zipfile.ZipFile(name, "w", 8) as z:
        z.writestr(
            "[Content_Types].xml",
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
        )
        z.writestr(
            "_rels/.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        )
        z.writestr(
            "3D/3dmodel.model",
            '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'
            + "".join(a)
            + "</resources><build>"
            + "".join(b)
            + "</build></model>",
        )
    with zipfile.ZipFile(name) as z:
        assert not z.testzip()
        for k in z.namelist():
            ET.fromstring(z.read(k))
        for o in ET.fromstring(z.read("3D/3dmodel.model"))[0]:
            v, f = o[0]
            m = tr.Trimesh(
                [[float(i) for i in q.attrib.values()] for q in v],
                [[int(i) for i in q.attrib.values()] for q in f],
            )
            assert m.is_volume


import sys

if "--viewer-only" not in sys.argv:
    for p in sorted(glob.glob("STL/*")):
        n = os.path.basename(p)[:-4]
        write("3MF/" + n + ".3mf", {n: tr.load(p)})
    write("Assembly_reference.3mf", S)
data = {
    n: [m.vertices.round(4).tolist(), m.faces.tolist()]
    for n, m in tr.load("preview.glb").geometry.items()
}
from build import mesh, M, md, loft, mirror

for name, m in tr.load("preview.glb").geometry.items():
    s = M(md.Mesh64(np.array(m.vertices), np.array(m.faces, dtype=np.uint64)))
    slope = 0 if name == "01_center" else (0.055 if name == "left_panel" else -0.055)
    if name.endswith("_panel"):
        # Keep the section within the rising wing all the way to the cap.
        clip = loft(
            [
                [(x, y, z) for x, z in [(0, -30), (240, -30), (240, h), (0, h)]]
                for y in [80, 224, *range(225, 266)]
                for h in [1 + 0.044 * (y - 88) + 14 * (max(y - 224, 0) / 40) ** 2]
            ]
        )
        cut = mesh(s ^ (clip if slope > 0 else mirror(clip)))
    elif name.endswith("_elevon"):
        from build import E0, E1, wing

        # The integral horn would bias a simple bounding-box midpoint upward.
        start, end = [wing.point(y, 0.90, 0)[2] for y in (E0, E1)]
        slope = (end - start) / (E1 - E0)
        normal = (0, slope if name.startswith("left") else -slope, -1)
        cut = mesh(
            s.trim_by_plane(normal, (slope * E0 - start) / np.linalg.norm(normal))
        )
    else:
        height = 1 if name == "01_center" else np.mean(m.bounds[:, 2])
        cut = mesh(s.trim_by_plane((0, 0, -1), -height))
    assert 0 < cut.volume < m.volume and cut.is_volume, name
    data[name + "_section"] = [cut.vertices.round(4).tolist(), cut.faces.tolist()]
os.makedirs("docs", exist_ok=True)
open("docs/index.html", "w").write(
    open("source/template")
    .read()
    .replace("MESH_DATA", json.dumps(data, separators=(",", ":")))
    .replace("DESIGN_DATA", open("viewer-geometry.json").read())
)
