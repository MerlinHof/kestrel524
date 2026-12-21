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
    page.locator("#mount").click()
    page.get_by_role("button", name="Explode").click()
    page.locator("canvas").screenshot(path="docs/mount.png")
    assert not errors, errors
    print(
        "Local offline preview rendered; explode, top view, elevon, cutaway, motor and hardware controls passed."
    )
