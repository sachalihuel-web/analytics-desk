from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright
import tempfile, shutil

root = Path(__file__).resolve().parents[1] / "docs"
temp = tempfile.TemporaryDirectory()
dest = Path(temp.name) / "analytics-desk"
shutil.copytree(root, dest)


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=temp.name))
Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://localhost:{srv.server_port}/analytics-desk/"
with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path=__import__("os").environ.get("CHROMIUM_PATH") or None,
        args=["--no-sandbox"],
    )
    ctx = b.new_context(viewport={"width": 1280, "height": 800}, accept_downloads=True)
    page = ctx.new_page()
    errors = []
    external = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on(
        "request",
        lambda r: external.append(r.url) if not r.url.startswith(base) else None,
    )
    ctx.route(
        "**/*",
        lambda route: (
            route.continue_() if route.request.url.startswith(base) else route.abort()
        ),
    )
    page.set_default_timeout(4000)
    for f in root.rglob("index.html"):
        rel = str(f.relative_to(root))
        resp = page.goto(base + rel)
        assert resp.status == 200
        assert page.locator("h1").count() == 1
    page.goto(base)
    page.locator("#search").fill("debugview")
    assert page.locator("#results a").count() == 1
    page.locator("#results a").click()
    assert page.locator("h1").inner_text() == "DebugView"
    page.locator('[data-step="0"]').check()
    page.locator("#complete").check()
    page.reload()
    assert (
        page.locator("#complete").is_checked()
        and page.locator('[data-step="0"]').is_checked()
    )
    assert "1 de 39" in page.locator("#progress-text").inner_text()
    page.locator("#theme").click()
    dark = page.locator("body").evaluate("e=>e.classList.contains('dark')")
    page.reload()
    assert page.locator("body").evaluate("e=>e.classList.contains('dark')") == dark
    page.goto(base + "recursos/")
    with page.expect_download() as d:
        page.locator("a[download]").first.click()
    assert d.value.suggested_filename == "plan-medicion.csv"
    page.goto(base + "dashboard/")
    codes = "USD CLP ARS EUR BRL MXN COP PEN UYU GBP".split()
    for field in ["source", "target"]:
        assert sorted(
            page.locator("#dash-" + field + " option").evaluate_all(
                "els=>els.map(e=>e.value)"
            )
        ) == sorted(codes)
    for code in codes:
        page.select_option("#dash-target", code)
        if code != "USD":
            assert page.is_disabled("#dash-export")
            page.fill("#dash-rate", "2")
            page.fill("#dash-date", "2026-01-01")
        with page.expect_download() as csv:
            page.click("#dash-export")
        data = csv.value.path().read_text()
        assert (
            "moneda_informe," + code in data
            and "revenue_informe," + ("250" if code == "USD" else "500") + "\n" in data
        )
    page.fill("#dash-sessions", "0")
    assert page.is_disabled("#dash-export")
    page.click("#preferences")
    page.check("#allow-analytics")
    page.check("#allow-clarity")
    page.click("#consent-save")
    page.reload()
    assert not page.evaluate("dataLayer.some(x=>x.event)")
    for width, height in [(1280, 800), (390, 844)]:
        page.set_viewport_size(dict(width=width, height=height))
        times = []
        for f in root.rglob("index.html"):
            page.goto(base + str(f.relative_to(root)))
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
                width,
                f,
            )
            assert page.evaluate(
                """document.documentElement.lang==='es' && !document.querySelector('img:not([alt])') && [...document.querySelectorAll('button,a')].every(e=>e.textContent.trim()||e.ariaLabel||e.title)"""
            ), f
            times.append(
                page.evaluate(
                    "performance.getEntriesByType('navigation')[0].loadEventEnd"
                )
            )
        page.goto(base)
        page.screenshot(path=f"analytics-desk-{width}.png")
        print(width, len(times), "páginas, carga local máxima ms", max(times))
    assert page.is_visible(".mobile-nav")
    page.fill("#search", "python")
    assert page.locator("#results a").count()
    assert not external and not errors, (external, errors)
    print("10 monedas, descarga, progreso, tema, búsqueda y medición desactivada OK")
    ctx.close()
    ctx = b.new_context()
    page = ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_default_timeout(4000)
    blocked = []

    def isolate(route):
        url = route.request.url
        if url.endswith("/assets/config.js"):
            route.fulfill(
                content_type="application/javascript",
                body="window.AD_CONFIG={enabled:true,gtm_id:'GTM-TEST',clarity_id:'test'}",
            )
        elif url.startswith(base):
            route.continue_()
        else:
            blocked.append(url)
            route.abort()

    ctx.route("**/*", isolate)
    guide = base + "guias/debugview/"
    page.goto(guide)
    assert page.evaluate(
        "dataLayer[0][1]==='default' && dataLayer[0][2].analytics_storage==='denied'"
    )
    page.click("#consent-reject")
    page.reload()
    assert not blocked and not page.evaluate("dataLayer.some(x=>x.event)")
    page.click("#preferences")
    page.check("#allow-analytics")
    page.click("#consent-save")
    page.check('[data-step="0"]')
    page.check("#complete")
    page.fill("#search", "debugview")
    page.wait_for_function("dataLayer.some(x=>x.event==='internal_search')")
    page.evaluate("scrollTo(0,document.documentElement.scrollHeight)")
    page.wait_for_function("dataLayer.some(x=>x.percent_scrolled===90)")

    def click_link(selector):
        page.locator(selector).first.evaluate(
            "a=>{a.addEventListener('click',e=>e.preventDefault());a.click()}"
        )

    def events():
        return page.evaluate("dataLayer.filter(x=>x.event && x.event!=='gtm.js')")

    click_link('a[href^="https://"]')
    rows = events()
    page.goto(base)
    click_link('a[href$="#cat-0"]')
    rows += events()
    page.goto(base + "recursos/")
    click_link("a[download]")
    rows += events()
    schema = dict(
        guide_view="guide_id category",
        guide_complete="guide_id category",
        template_download="file_name",
        internal_search="result_count",
        category_navigation="category category_id",
        reading_depth="percent_scrolled",
        external_link_click="link_domain",
        instruction_interaction="step_id checked",
        checklist_interaction="step_id checked",
    )
    assert {r["event"] for r in rows} == set(schema), rows
    for r in rows:
        assert (
            set(r) == {"event", *schema[r["event"]].split()} and None not in r.values()
        ), r
    assert (
        all("googletagmanager.com/gtm.js?id=GTM-TEST" in u for u in blocked) and blocked
    )
    page.click("#preferences")
    with page.expect_navigation():
        page.click("#consent-reject")
    blocked.clear()
    page.goto(guide)
    assert not blocked and not events() and not errors, errors
    print("Consentimiento, revocación y 9 eventos aislados OK", rows)
    page.click("#preferences")
    page.check("#allow-clarity")
    page.click("#consent-save")
    page.wait_for_load_state("networkidle")
    assert (
        blocked == ["https://www.clarity.ms/tag/test"] and not events() and not errors
    )
    print("Clarity aislado OK")
    b.close()
srv.shutdown()
