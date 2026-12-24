"""Prueba el catálogo, la vista móvil, el arranque offline y una actualización real."""
from pathlib import Path
from tempfile import TemporaryDirectory
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
import shutil
import os
import re
import json
import time
from playwright.sync_api import sync_playwright

source = Path(__file__).resolve().parent.parent
sw_source = (source/'sw.js').read_text()
version = json.loads(re.search(r'\{"type":"PWA_RELEASE_NOTES"[^}]+\}',sw_source).group())['version']
next_version = version + '.3'
initial_label = 'Versión ' + version
next_label = 'Versión ' + next_version
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

with TemporaryDirectory() as tmp:
    root = Path(tmp) / 'LudotecaLogica'
    shutil.copytree(source, root)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=tmp))
    Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}/LudotecaLogica/'
    try:
        with sync_playwright() as p:
            executable = os.environ.get('CHROMIUM_PATH') or shutil.which('chromium')
            browser = p.chromium.launch(executable_path=executable, args=['--no-sandbox'])
            context = browser.new_context(viewport={'width':1280,'height':900})
            page = context.new_page()
            errors=[]
            page.on('pageerror',lambda e: errors.append(str(e)))
            page.goto(url)
            page.locator('#pwa-settings-open').click()
            page.get_by_text('Portal preparado para abrirse sin conexión.').wait_for()
            assert page.locator('#pwa-settings-menu .pwa-appearance').is_visible()
            page.locator('#pwa-settings-close').click()
            assert page.locator('#pwa-settings-open').evaluate('e=>document.activeElement===e')
            for selector in ('#version','#pwa-share-open','#pwa-manual-check','#pwa-settings-open'): assert page.locator('#pwa-dock '+selector).is_visible()
            page.wait_for_function('Boolean(navigator.serviceWorker.controller)')
            assert page.title()=='Ludoteca Lógica'
            assert page.locator('.game-card').count()==2
            assert page.get_by_role('link',name='Jugar a Numeritos').get_attribute('href')=='https://nachomartinez1996.github.io/ElNumerito/'
            assert page.get_by_role('link',name='Jugar a SudokuLab').get_attribute('href')=='https://nachomartinez1996.github.io/SudokuLab/'
            assert not page.locator('#update-notice').is_visible()
            assert page.locator('#version').inner_text()==initial_label
            print('OK catálogo, enlaces y versión inicial')
            if os.environ.get('PREVIEW_PATH'): page.screenshot(path=os.environ['PREVIEW_PATH'],full_page=True)
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.locator('#pwa-dock').evaluate("e=>getComputedStyle(e).position==='fixed' && Math.abs(e.getBoundingClientRect().bottom-innerHeight)<1")
            assert page.locator('#pwa-dock').evaluate("e=>parseFloat(getComputedStyle(document.body).paddingBottom)>=e.getBoundingClientRect().height-1")
            assert page.locator('.game-card').nth(1).bounding_box()['y']>page.locator('.game-card').nth(0).bounding_box()['y']
            print('OK diseño móvil sin desplazamiento horizontal')
            if os.environ.get('MOBILE_PREVIEW_PATH'): page.screenshot(path=os.environ['MOBILE_PREVIEW_PATH'],full_page=True)
            context.set_offline(True)
            page.reload()
            page.get_by_text('Sin conexión',exact=True).wait_for()
            assert page.locator('.game-card').count()==2
            assert page.locator('#version').inner_text()==initial_label
            print('OK portal y catálogo disponibles sin internet')
            context.set_offline(False)
            initial_html=(root/'index.html').read_text()
            initial_notes=json.loads(re.search(r'\{"type":"PWA_RELEASE_NOTES"[^}]+\}',sw_source).group())
            def publish(v,entries):
                notes={'type':'PWA_RELEASE_NOTES','version':v,'notes':entries[-1][1],'history':initial_notes['history']+entries}
                (root/'index.html').write_text(initial_html.replace(initial_label,'Versión '+v).replace('name="pwa-version" content="'+version+'"','name="pwa-version" content="'+v+'"'))
                (root/'sw.js').write_text(re.sub(r'\{"type":"PWA_RELEASE_NOTES"[^}]+\}',lambda _:json.dumps(notes,ensure_ascii=False,separators=(',',':')),sw_source.replace("PREFIX+'"+version+"'", "PREFIX+'"+v+"'")))
                (root/'pwa-release.json').write_text(json.dumps({'version':v}))
            publish(version+'.1',[[version+'.1','Prueba de novedades. B']])
            page.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())")
            page.locator('#update-notice').wait_for(state='visible',timeout=15000)
            assert page.locator('#version').inner_text()==initial_label
            page.locator('#later').click()
            assert not page.locator('#update-notice').is_visible()
            assert page.locator('#version').inner_text()==initial_label
            print('OK detecta actualización real y permite posponerla')
            # Evitar que dos publicaciones sintéticas compartan el Last-Modified de HTTP (segundos).
            time.sleep(1.2)
            publish(next_version,[[version+'.1','Prueba de novedades. B'],[version+'.2','Prueba de novedades. C'],[next_version,'Prueba de novedades. D']])
            page.locator('#pwa-manual-check').click()
            try:
                page.wait_for_function("document.querySelector('#pwa-manual-feedback').textContent==='Hay una actualización pendiente.'",timeout=30000)
            except Exception:
                print('Estado de comprobación:',page.locator('#pwa-manual-feedback').inner_text(),flush=True)
                raise
            page.locator('#update-notice').wait_for(state='visible',timeout=15000)
            page.get_by_text('¿Qué trae esta actualización?',exact=True).click()
            page.get_by_text('Prueba de novedades. D',exact=False).wait_for()
            assert 'Prueba de novedades. B' in page.locator('#update-notice').inner_text()
            assert 'Prueba de novedades. C' in page.locator('#update-notice').inner_text()
            page.locator('#update').click()
            page.wait_for_function("label => document.querySelector('#version')?.textContent===label",arg=next_label,timeout=20000)
            page.locator('.game-card').nth(1).wait_for()
            assert not page.locator('#update-notice').is_visible()
            context.set_offline(True)
            page.reload()
            assert page.locator('#version').inner_text()==next_label
            assert page.locator('.game-card').count()==2
            assert not errors,errors
            print('OK aplica actualización voluntaria y mantiene funcionamiento offline')
            browser.close()
    finally:
        server.shutdown()
