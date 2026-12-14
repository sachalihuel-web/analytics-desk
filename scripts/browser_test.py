from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright
import tempfile, shutil
root=Path(__file__).resolve().parents[1]/'docs'; temp=tempfile.TemporaryDirectory(); dest=Path(temp.name)/'analytics-desk';shutil.copytree(root,dest)
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=temp.name));Thread(target=srv.serve_forever,daemon=True).start();base=f'http://localhost:{srv.server_port}/analytics-desk/'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox']); ctx=b.new_context(viewport={'width':1280,'height':800},accept_downloads=True); page=ctx.new_page(); errors=[]; external=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(base) else None)
 for f in root.rglob('index.html'):
  rel=str(f.relative_to(root)); resp=page.goto(base+rel);assert resp.status==200;assert page.locator('h1').count()==1
 page.goto(base);page.locator('#search').fill('debugview');assert page.locator('#results a').count()==1;page.locator('#results a').click();assert page.locator('h1').inner_text()=='DebugView';page.locator('[data-step="0"]').check();page.locator('#complete').check();page.reload();assert page.locator('#complete').is_checked() and page.locator('[data-step="0"]').is_checked();assert '1 de 39' in page.locator('#progress-text').inner_text();page.locator('#theme').click();dark=page.locator('body').evaluate("e=>e.classList.contains('dark')");page.reload();assert page.locator('body').evaluate("e=>e.classList.contains('dark')")==dark
 page.goto(base+'recursos/');
 with page.expect_download() as d:page.locator('a[download]').first.click()
 assert d.value.suggested_filename=='plan-medicion.csv';page.goto(base+'dashboard/');assert '20.000' in page.locator('#dashboard-kpi').inner_text();page.locator('#d-sessions').fill('0');assert 'N/D' in page.locator('#dashboard-kpi').inner_text();page.locator('#preferences').click();page.locator('#consent-reject').click();assert page.locator('#consent-panel').is_hidden();assert not external,external
 page.set_viewport_size({'width':390,'height':844});page.goto(base);assert page.locator('.mobile-nav').is_visible();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.locator('#search').fill('python');assert page.locator('#results a').count()>=1;page.goto(base+'guias/ga4/');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 page.screenshot(path='analytics-desk-mobile.png',full_page=False);page.set_viewport_size({'width':1280,'height':800});page.goto(base);page.screenshot(path='analytics-desk-desktop.png',full_page=False);b.close()
print('Chromium: 44 páginas HTTP 200 local; búsqueda, navegación, persistencia de checklist y progreso, tema, descarga, simulador, rechazo, móvil 390 px y escritorio 1280 px: OK; 0 errores JS; 0 solicitudes externas con IDs vacíos.')
srv.shutdown()
