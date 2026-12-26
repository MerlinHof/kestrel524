"""Optional offline browser smoke check: pip install playwright; playwright install chromium."""

from pathlib import Path
from math import atan2, radians
import numpy as np
from scipy.spatial.transform import Rotation
from linkage_reference import crank_intersections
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
    page.goto(Path("docs/offline.html").resolve().as_uri())
    spin = page.locator("#spin")
    assert spin.inner_text() == "Pause prop"
    # The published legacy snapshot and regenerated standalone viewer can
    # differ in defaults; exercise both through the same controls.
    if not spin.is_disabled():
        page.locator("#kit").click()
    assert spin.is_disabled()
    assert page.evaluate("frameRequest === 0")
    bare = page.locator("canvas").evaluate("(c)=>c.toDataURL()")
    page.locator("#kit").click()
    assert spin.is_enabled()
    assert page.locator("canvas").evaluate("(c)=>c.toDataURL()") != bare
    assert page.evaluate("Math.abs(PROP_RADIANS_PER_MS * 4000 - 2 * Math.PI) < 1e-9")
    spin.click()
    before = page.evaluate("propAngle")
    page.wait_for_timeout(175)
    assert page.evaluate("propAngle") == before
    assert page.evaluate("""() => ['show_prop_blade-1','show_prop_blade1','show_motor_bell',
        'show_pack_cell0','show_esc','show_fc','show_receiver']
        .every(k=> detailParts[k][1].length > 8)""")
    page.get_by_role("button", name="Spin prop").click()
    page.wait_for_function("(old) => propAngle !== old", arg=before)
    page.get_by_role("button", name="Pause prop").click()
    quiet = ctx.new_page()
    quiet.emulate_media(reduced_motion="reduce")
    quiet.goto(Path("docs/offline.html").resolve().as_uri())
    assert quiet.get_by_role("button", name="Spin prop").is_visible()
    quiet.close()
    page.locator("#kit").click()
    assert spin.is_disabled()
    assert spin.inner_text() == "Spin prop"
    assert page.evaluate("frameRequest === 0")
    assert page.locator("canvas").evaluate("(c)=>c.toDataURL()") == bare

    assert (
        page.evaluate('Object.keys(parts).filter(k=>k.includes("_dowel_")).length')
        == 18
    )
    # Long triangles around the balance marks must shade like the flat belly.
    page.get_by_role("button", name="Belly").click()
    assert page.evaluate("""() => {
        const [v,f]=parts['left_center'], n=shadeCache.get('left_center').corners;
        const ids = new Set(geom.separateNormals['left_center']);
        let checked=0;
        for (const [i,face] of f.entries()){
            const flat=face.every(j=>Math.abs(v[j][2]-geom.bellyPlaneZ)<=.003);
            if(flat!==ids.has(i)) return false;
            if(!flat) continue;
            if(Math.max(...face.map(j=>v[j][0]))-Math.min(...face.map(j=>v[j][0]))<10) continue;
            for(let k=0;k<3;k++) if(n[9*i+3*k+2]>-.9999) return false;
            checked++;
        }
        return checked>0;
    }""")
    page.get_by_role("button", name="Perspective").click()
    frame = page.locator("canvas").evaluate("(c)=>c.toDataURL()")
    page.get_by_role("button", name="Explode").click()
    page.wait_for_timeout(650)
    assert page.locator("canvas").evaluate("(c)=>c.toDataURL()") != frame
    page.get_by_role("button", name="Top").click()
    page.locator("#ang").evaluate(
        "(el)=>{el.value=12;el.dispatchEvent(new Event('input'))}"
    )
    page.wait_for_function("val.textContent === '12°'")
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
    page.wait_for_timeout(650)
    page.locator("#surface").select_option("cut")
    assert page.get_by_role("button", name="Lift lids").is_disabled()
    assert page.evaluate("""() => {
        const ids=['02_hatch','left_cover','right_cover'];
        const [grip]=parts['04_grip'];
        return ids.every(n=>parts[n][0].every(p=>p[2]>ASSEMBLED_CUT_Z)) &&
            grip.every(p=>p[2]<ASSEMBLED_CUT_Z);
    }""")
    cut = page.locator("canvas").evaluate("(c)=>c.toDataURL()")
    if os.environ.get("UPDATE_PREVIEW_IMAGES") == "1":
        page.locator("canvas").screenshot(path="docs/grid.png")
    page.locator("#kit").click()
    assert page.locator("canvas").evaluate("(c)=>c.toDataURL()") != cut
    if os.environ.get("UPDATE_PREVIEW_IMAGES") == "1":
        page.locator("canvas").screenshot(path="docs/cutaway.png")
    page.get_by_role("button", name="Explode").click()
    page.wait_for_timeout(650)
    assert page.locator("canvas").evaluate("(c)=>c.toDataURL()") != cut
    assert page.evaluate("""() => ['02_hatch','left_cover','right_cover','04_grip']
        .every(n=>Math.max(...parts[n+'_section'][0].map(p=>p[2])) <
             Math.max(...parts[n][0].map(p=>p[2])))""")
    page.get_by_role("button", name="Explode").click()
    page.locator("#surface").select_option("solid")
    page.locator("#link").click()
    # Viewer substitutes only the two wire illustrations; reference CAD stays intact.
    assert page.evaluate("""() => {
        const rendered=Object.fromEntries(baseMeshes);
        return ['left','right'].every(side =>
            rendered[side+'_rod']===paperclipMeshes[side+'_rod'] &&
            rendered[side+'_rod']!==parts[side+'_rod'] &&
            rendered[side+'_arm']===parts[side+'_arm'] &&
            !(side+'_stud' in rendered) && !(side+'_pin' in rendered));
    }""")
    neutral = page.locator("canvas").evaluate("(c)=>c.toDataURL()")
    page.locator("#ang").evaluate("(el)=>{el.value=18;el.dispatchEvent(new Event('input'))}")
    page.wait_for_function("val.textContent === '18°'")
    assert page.locator("canvas").evaluate("(c)=>c.toDataURL()") != neutral
    page.get_by_role("button", name="Center", exact=True).click()
    for deg in [-25, 0, 25]:
        assert page.evaluate(
            """d=>{const k=linkage(d*Math.PI/180),a=geom.armBall,b=geom.hornBall;
        return Math.hypot(...minus(k.arm(a),k.rod(a)))<1e-6&&Math.hypot(...minus(k.rotate(b),k.rod(b)))<1e-6}""",
            deg,
        )
    # An independent geometric solution checks the actual servo angle,
    # beyond testing that the two visual transforms agree with one another.
    for deg in (-25, 0, 25):
        pose = page.evaluate("""d=>{const [a,b]=geom.hinge;
            const k=linkage(d*Math.PI/180), {armBall,hornBall,armPivot}=geom;
            return {a,b,armBall,hornBall,armPivot,arm:k.arm(armBall)};}""", deg)
        origin, tip, arm, horn, pivot = (
            np.array(pose[key]) for key in ("a", "b", "armBall", "hornBall", "armPivot")
        )
        axis = (tip - origin) / np.linalg.norm(tip - origin)
        target = origin + Rotation.from_rotvec(axis * radians(deg)).apply(horn - origin)
        expected = crank_intersections(pivot, arm, target, np.linalg.norm(horn - arm))
        actual = np.array(pose["arm"]) - pivot
        theta = atan2(actual[0], actual[2])
        assert min(abs(theta - value) for value in expected) < 1e-8, (deg, theta, expected)

    if os.environ.get("UPDATE_PREVIEW_IMAGES") == "1":
        page.locator("canvas").screenshot(path="docs/linkage.png")
    page.locator("#surface").select_option("cut")
    page.get_by_role("button", name="Belly").click()
    assert page.evaluate("""() => {
        const key='left_center_section', [v,f]=parts[key];
        const shown=geom.separateNormals[key];
        if(shown.length === 0) return false;
        return shown.every(i => f[i].every(j => Math.abs(v[j][2]-geom.bellyPlaneZ)<=.003));
    }""")
    page.locator("#surface").select_option("solid")
    page.locator("#mount").click()
    page.get_by_role("button", name="Explode").click()
    if os.environ.get("UPDATE_PREVIEW_IMAGES") == "1":
        page.locator("canvas").screenshot(path="docs/mount.png")
    assert not errors, errors
    print(
        "Local offline preview rendered; prop animation, pause, reduced motion, explode, top view, elevon, cutaway, motor, paperclip-wire linkage and hardware controls passed."
    )
