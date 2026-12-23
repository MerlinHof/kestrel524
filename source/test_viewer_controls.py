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
        # Zoom must keep the cursor's world-space point fixed after panning.
        anchor=[x+150,y+40]
        old=page.evaluate('[zoom,panX,panY]')
        pos=page.evaluate("(p)=>{const c=document.querySelector('canvas'),r=c.getBoundingClientRect();return [(p[0]-r.left)*c.width/r.width-c.width/2,(p[1]-r.top)*c.height/r.height-c.height/2]}",anchor)
        page.mouse.move(*anchor);page.mouse.wheel(0,-120)
        page.wait_for_timeout(300)
        new=page.evaluate('[zoom,panX,panY]')
        assert new[0]>old[0]
        assert abs((pos[0]-old[1])/old[0]-(pos[0]-new[1])/new[0])<1.0
        assert abs((pos[1]-old[2])/old[0]-(pos[1]-new[2])/new[0])<1.0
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
        assert page.locator('#pins').count()==0
        page.locator('#surface').select_option('xray')
        assert page.evaluate("strokeCount") > 0
        page.locator('#surface').select_option('solid')
        page.get_by_role('button',name='Fit view').click()
        assert page.evaluate('panX===0&&panY===0')
        assert not errors,errors
        print('Online viewer controls passed.')
        browser.close()
finally:
    server.shutdown()
