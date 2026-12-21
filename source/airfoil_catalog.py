"""Section definitions and checksum-pinned UIUC coordinate inputs."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import numpy as np

UIUC = "https://m-selig.ae.illinois.edu/ads/coord/"
EXTERNAL = {
    "mh45": "38ce3aae09afa6478de9584cba1a7124e3031e324f2f521630c11795580c1612",
    "mh60": "6e57df45bfab97540a7035459a1fbbfaf7563fc869d6bfe01544707cf1b7b57e",
    "mh61": "c4128cfbf597404956496ff5ff4171c77970ef2d6e120582ca731e5a45ea4b7e",
    "mh62": "af9eca4bb64f06e82fb68f73acbd689e8cf93b3535676ef65ac060a83914cd9a",
    "e184": "bcb48686a6d6d736f6547c4b01202b07433c85e596b652620cc7cacafca98cee",
    "e186": "77dc725a3d490176352e41461af7acd2f3b0a642288bb86939e5a50948f38200",
    "eh2012": "16b322d5c69838a9d6be0933db80d683efcd015c772ce37254786514a1a35384",
    "s5010": "763b2906cea5eaa582743f0150b3a83a54fff25eae629f6e285741e95c3b5fa2",
    "sd7003": "e1d21453019f58d609c7ddeab4a67829d489a116e3684fd57273215ec8727714",
    "e387": "98aa8a4076edbfd1c52e3a2d0cf17b1ef1cbc51ae5da3ab8e5361047b89ee523",
    "ag35": "60a9404d4ee627329804e7a78038e9055ab2070ba436a3dcb5b90ac2b4b40fb7",
    "rg15": "e8624cf178c86ccadb373666f194c73ad09960da0c77d53d12e456106859151d",
}
ANALYTIC = ("R10", "NACA0012", "NACA2412", "Kestrel-reflex-low", "Kestrel-reflex-high")


def read_uiuc(name, cache, download=False):
    path = Path(cache) / (name + ".dat")
    if not path.exists():
        if not download:
            raise FileNotFoundError(f"{path}: run once with --download")
        with urlopen(UIUC + name + ".dat", timeout=20) as response:
            data = response.read(100_000)
        if sha256(data).hexdigest() != EXTERNAL[name]:
            raise ValueError(f"{name}: source checksum changed")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != EXTERNAL[name]:
        raise ValueError(f"{name}: coordinate checksum mismatch")
    rows = []
    for line in raw.decode("ascii").splitlines()[1:]:
        try:
            a, b = map(float, line.split())
        except ValueError:
            continue
        if not -0.02 <= a <= 1.02:
            raise ValueError(f"{name}: expected perimeter coordinates")
        rows.append((a, b))
    return np.array(rows)


def analytic(name, thickness=0.115, chord=100):
    x = (1 - np.cos(np.linspace(0, np.pi, 251))) / 2
    t = 5 * thickness * (.2969*np.sqrt(x)-.126*x-.3516*x**2+.2843*x**3-.1036*x**4)
    if name.startswith("NACA"):
        camber = np.where(x < .4, .02/.4**2*(.8*x-x*x), .02/.6**2*(.2+.8*x-x*x)) if name == "NACA2412" else 0
    else:
        t += .5/chord*x
        camber = {"R10": .009, "Kestrel-reflex-low": .0045, "Kestrel-reflex-high": .0135}[name]*x**5
    return np.vstack([np.c_[x[::-1], (camber+t)[::-1]], np.c_[x[1:],(camber-t)[1:]]])


def surfaces(raw):
    """Return chord-normalized upper/lower ordinates; preserve input trailing-edge gap."""
    a = raw.copy()
    i = np.argmin(a[:, 0])
    if i == 0 or i == len(a)-1:
        raise ValueError("Expected trailing edge to leading edge and back")
    a[:, 0] = (a[:, 0]-a[i, 0]) / (max(a[0, 0], a[-1, 0])-a[i, 0])
    a[:, 1] -= a[i, 1] * (1-a[:, 0]) + (a[0, 1]+a[-1, 1])/2*a[:, 0]
    p, q = a[:i+1][::-1], a[i:]
    if p[:, 1].max() < q[:, 1].max():
        p, q = q, p
    if np.min(np.diff(p[:,0])) < -0.004 or np.min(np.diff(q[:,0])) < -0.004:
        raise ValueError("Coordinates reverse along a surface")
    def sample(surface, x):
        j = np.argsort(surface[:,0])
        return np.interp(x, surface[j,0], surface[j,1])
    return lambda x: (sample(p,x), sample(q,x))
