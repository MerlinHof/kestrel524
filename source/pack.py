import trimesh as tr, glob, zipfile, os, json, numpy as np, xml.etree.ElementTree as ET
from design import AIRFRAME_STEMS, PRINT_ENVELOPE_MM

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
    # Stable archive metadata makes repeat builds byte-comparable on the same
    # pinned toolchain instead of changing every 3MF on each run.
    with zipfile.ZipFile(name, "w") as archive:
        def entry(path, content):
            info = zipfile.ZipInfo(path, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED,
                             compresslevel=9)

        entry(
            "[Content_Types].xml",
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
        )
        entry(
            "_rels/.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        )
        entry(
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
        resources, build = ET.fromstring(z.read("3D/3dmodel.model"))
        assert [o.get("id") for o in resources] == [i.get("objectid") for i in build]
        assert [o.get("name") for o in resources] == list(d)
        for o in resources:
            v, f = o[0]
            vertices = np.asarray([[float(q.get(axis)) for axis in "xyz"] for q in v])
            faces = np.asarray([[int(q.get(i)) for i in ("v1", "v2", "v3")] for q in f])
            reference = d[o.get("name")]
            assert np.allclose(vertices, reference.vertices, atol=5.1e-7, rtol=0), name
            assert np.array_equal(faces, reference.faces), name
            m = tr.Trimesh(vertices, faces)
            assert m.is_volume, name
            if len(d) == 1:  # Assembled reference intentionally exceeds the bed.
                assert np.all(m.bounds[0] >= -1e-6), (name, m.bounds)
                assert np.all(m.bounds[1] <= np.asarray(PRINT_ENVELOPE_MM) + 1e-6), (name, m.bounds)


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
from build import mesh, M, md, loft, mirror, B
geom = json.load(open("viewer-geometry.json"))

for name, m in tr.load("preview.glb").geometry.items():
    s = M(md.Mesh64(np.array(m.vertices), np.array(m.faces, dtype=np.uint64)))
    if name.endswith("_panel"):
        # Keep the section within the rising wing all the way to the cap.
        clip = loft(
            [
                [(x, y, z) for x, z in [(-5, -40), (350, -40), (350, h), (-5, h)]]
                for y, h in geom["cutProfile"] if y >= B/2-3
            ]
        )
        cut = mesh(s ^ (clip if name.startswith("left") else mirror(clip)))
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
        height = 1 if name.endswith("_center") else np.mean(m.bounds[:, 2])
        cut = mesh(s.trim_by_plane((0, 0, -1), -height))
    assert 0 < cut.volume < m.volume and cut.is_volume, name
    data[name + "_section"] = [cut.vertices.round(4).tolist(), cut.faces.tolist()]
geom = json.load(open("viewer-geometry.json"))
# Export classified triangle indices for both solid and cutaway. CAD provides
# the plane; the shading algorithm should not know a part's absolute height.
geom["separateNormals"] = {}
for key in (n+suffix for n in AIRFRAME_STEMS if n.endswith("_center") for suffix in ("", "_section")):
    verts, faces = map(np.asarray, data[key])
    on_plane = np.abs(verts[:, 2] - geom["bellyPlaneZ"]) <= .003
    ids = np.flatnonzero(on_plane[faces].all(axis=1))
    assert len(ids), f"Missing belly surface in {key}"
    geom["separateNormals"][key] = ids.tolist()
os.makedirs("docs", exist_ok=True)
open("docs/offline.html", "w").write(
    open("source/template")
    .read()
    .replace("VIEWER_HARDWARE_JS", open("source/viewer_hardware.js").read())
    .replace("MESH_DATA", json.dumps(data, separators=(",", ":")))
    .replace("DESIGN_DATA", json.dumps(geom, separators=(",", ":")))
)

from refresh_viewer import refresh
refresh()
