"""Optional offline browser smoke check: pip install playwright; playwright install chromium."""

from pathlib import Path
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=os.environ.get("CHROMIUM_EXECUTABLE"), args=["--no-sandbox"]
    )
    ctx = browser.new_context(offline=True)
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(Path("docs/index.html").resolve().as_uri())
    assert (
        page.evaluate('Object.keys(parts).filter(k=>k.includes("_dowel_")).length')
        == 12
    )
    # Long triangles around the balance marks must shade like the flat belly.
    page.get_by_role("button", name="Belly").click()
    assert page.evaluate("""() => {
        const [v,f]=parts['01_center'], n=shadeCache.get('01_center').corners;
        let checked=0;
        for (const [i,face] of f.entries()){
            if(!face.every(j=>Math.abs(v[j][2]+13)<=.003)) continue;
            if(Math.max(...face.map(j=>v[j][0]))-Math.min(...face.map(j=>v[j][0]))<10) continue;
            for(let k=0;k<3;k++) if(n[9*i+3*k+2]>-.9999) return false;
            checked++;
        }
        return checked>0;
    }""")
    page.get_by_role("button", name="Perspective").click()
    frame = page.locator("canvas").evaluate("(c)=>c.toDataURL()")
    page.get_by_role("button", name="Explode").click()
    assert page.locator("canvas").evaluate("(c)=>c.toDataURL()") != frame
    page.get_by_role("button", name="Top").click()
    page.locator("#ang").evaluate(
        "(el)=>{el.value=12;el.dispatchEvent(new Event('input'))}"
    )
    assert page.locator("#val").inner_text() == "12°"
    page.locator("#surface").select_option("solid")
    solid = page.locator("canvas").evaluate("(c)=>c.toDataURL()")
    page.locator("#surface").select_option("xray")
    xray = page.locator("canvas").evaluate("(c)=>c.toDataURL()")
    assert xray != solid
    assert page.locator("#surface option").all_text_contents() == [
        "Solid",
        "X-ray",
        "Cutaway",
    ]
    assert page.evaluate(
        'Object.keys(parts).filter(k=>k.endsWith("_section")).length*2===Object.keys(parts).length'
    )
    page.get_by_role("button", name="Explode").click()
    page.get_by_role("button", name="Center", exact=True).click()
    page.locator("#surface").select_option("cut")
    page.get_by_role("button", name="Lift lids").click()
    cut = page.locator("canvas").evaluate("(c)=>c.toDataURL()")
    page.locator("canvas").screenshot(path="docs/grid.png")
    page.locator("#kit").click()
    assert page.locator("canvas").evaluate("(c)=>c.toDataURL()") != cut
    page.locator("canvas").screenshot(path="docs/cutaway.png")
    page.locator("#surface").select_option("solid")
    page.get_by_role("button", name="Lift lids").click()
    page.locator("#link").click()
    for deg in [-25, 0, 25]:
        assert page.evaluate(
            """d=>{const k=linkage(d*Math.PI/180),a=geom.armBall,b=geom.hornBall;
        return Math.hypot(...minus(k.arm(a),k.rod(a)))<1e-6&&Math.hypot(...minus(k.rotate(b),k.rod(b)))<1e-6}""",
            deg,
        )
    page.locator("canvas").screenshot(path="docs/linkage.png")
    page.locator("#mount").click()
    page.get_by_role("button", name="Explode").click()
    page.locator("canvas").screenshot(path="docs/mount.png")
    assert not errors, errors
    print(
        "Local offline preview rendered; explode, top view, elevon, cutaway, motor, articulated linkage and hardware controls passed."
    )
