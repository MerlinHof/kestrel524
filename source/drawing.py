"""Generate the two carrier views from the actual assembly mesh."""
from pathlib import Path
import trimesh as tr

mesh = tr.load("layout.glb").geometry["03_motor"]
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="510" viewBox="0 0 1120 510">
<rect width="1120" height="510" fill="#eff5f5" rx="22"/>
<g font-family="DejaVu Sans, sans-serif" fill="#153841" text-anchor="middle">
<text x="560" y="40" font-weight="bold" font-size="18" letter-spacing="3">KESTREL 620   /   R23     •     MOTOR CARRIER</text>
<path stroke="#b4caca" d="M560 75V470"/>''']
for cx,station,side,title,label in [(280,157,1,'Airframe face','9 × 9 mm motor pattern   ·   Ø1.90'),
                                    (840,161,-1,'Motor face','20 × 17 mm carrier pattern   ·   Ø2.20')]:
    parts = mesh.section([1,0,0],[station,0,0]).discrete
    contour = ''
    for loop in parts:
        contour += 'M'+'L'.join(f'{cx+side*12*y:.2f},{246-12*z:.2f}' for x,y,z in loop)+'Z'
    svg.append(f'<text x="{cx}" y="83" font-size="23" font-weight="bold">{title}</text>')
    svg.append(f'<path d="{contour}" fill="#cee3e3" stroke="#154454" stroke-width="2" fill-rule="evenodd"/>')
    for s in (-1,1):
        for t in (-1,1):
            y,z,r = (4.5*s,4.5*t,.95) if side==1 else (10*s,8.5*t,1.1)
            svg.append(f'<circle cx="{cx+12*y}" cy="{246-12*z}" r="{12*(2.2+r)/2}" stroke="#ec9a48" stroke-width="{12*(2.2-r)-1}" fill="none"/>')
    svg.append(f'<text x="{cx}" y="429" font-size="19">{label}</text>')
svg.append('''<text x="560" y="483" font-size="17" font-weight="bold">Orange seats   /   Ø4.40 × 2.25 mm deep   /   3.15 mm remaining</text></g></svg>''')
Path("docs/carrier.svg").write_text('\n'.join(svg))
