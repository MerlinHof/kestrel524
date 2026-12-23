"""Browser-only checks of the online view; no geometry regeneration."""
import os
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root/'docs')))
Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE'),args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':1200,'height':820})
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        page.wait_for_function("typeof window.draw==='function'",timeout=60000)
        assert page.locator('#kit').get_attribute('aria-pressed')=='true'
        page.get_by_role('button',name='Pause prop').click()
        canvas=page.locator('canvas')
        box=canvas.bounding_box()
        x,y=box['x']+box['width']/2,box['y']+box['height']/2
        page.mouse.move(x,y);page.mouse.down(button='right')
        page.mouse.move(x+80,y+30,steps=4);page.mouse.up(button='right')
        page.wait_for_timeout(300)
        assert page.evaluate('panX')>0
        camera=page.evaluate('[az,el,zoom,panX,panY]')
        page.locator('#surface').select_option('cut')
        assert page.evaluate('[az,el,zoom,panX,panY]')==camera
        page.locator('#surface').select_option('solid')
        page.locator('#explode').click();page.wait_for_function('explosion===1')
        page.locator('#explode').click();page.wait_for_function('explosion===0')
        page.locator('#lids').click();page.wait_for_function('lift===1')
        page.locator('#lids').click();page.wait_for_function('lift===0')
        page.evaluate("() => {window.strokeCount=0; const c=document.querySelector('canvas').getContext('2d');const original=c.stroke.bind(c); c.stroke=(...args)=>{window.strokeCount++;return original(...args)}; }")
        page.evaluate("draw()")
        assert page.evaluate("strokeCount") == 0, "Solid must not draw through-shell outlines"
        before=canvas.evaluate('(c)=>c.toDataURL()')
        page.locator('#pins').click()
        assert page.evaluate("strokeCount") == 0
        # Hidden pins may make no visible difference at this angle.
        page.locator('#surface').select_option('xray')
        assert page.evaluate("strokeCount") > 0
        page.locator('#surface').select_option('solid')
        page.locator('#pins').click()
        page.get_by_role('button',name='Fit view').click()
        assert page.evaluate('panX===0&&panY===0')
        assert not errors,errors
        print('Online viewer controls passed.')
        browser.close()
finally:
    server.shutdown()
