from collections import Counter
from urllib.parse import parse_qs, urlsplit
import json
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
    page.locator("#search").focus()
    page.keyboard.type("debugview")
    assert page.locator("#results a").count() == 1
    search_status = page.get_by_role("status").and_(page.locator("#search-status"))
    assert search_status.inner_text() == "1 resultado"
    page.keyboard.press("Escape")
    assert page.locator("#search").evaluate("el => el === document.activeElement")
    assert not page.locator("#results").is_visible()
    page.locator("#search").fill("")
    assert search_status.inner_text() == ""
    page.keyboard.type("debugview")
    page.keyboard.press("Tab")
    assert page.locator("#results a").evaluate("el => el === document.activeElement")
    page.keyboard.press("Enter")
    page.get_by_role("heading", level=1, name="DebugView", exact=True).wait_for()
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
    page.locator("#consent-save").focus()
    page.keyboard.press("Enter")
    assert page.locator("#preferences").evaluate("el => el === document.activeElement")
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
    def click_link(selector):
        page.locator(selector).first.evaluate(
            "a=>{a.addEventListener('click',e=>e.preventDefault());a.click()}"
        )

    def events():
        return page.evaluate("dataLayer.filter(x=>x.event && x.event!=='gtm.js')")

    def counts(rows):
        return Counter(json.dumps(row, sort_keys=True) for row in rows)

    def assert_events(action, actual, expected):
        observed, wanted = counts(actual), counts(expected)
        assert observed == wanted, (
            f"{action}: missing={dict(wanted - observed)}, "
            f"extra={dict(observed - wanted)}"
        )

    def event(name, **params):
        return {"event": name, **params}

    # Locator actions can scroll incidental amounts. Test depth separately from
    # all other events, then assert the full page to catch delayed emissions.
    def non_depth():
        return [row for row in events() if row["event"] != "reading_depth"]

    guide_params = {"guide_id": "debugview", "category": "Analítica digital"}
    view = event("guide_view", **guide_params)
    complete = event("guide_complete", **guide_params)
    search = event("internal_search", result_count=1)
    external_click = event("external_link_click", link_domain="support.google.com")
    expected_guide = [view]
    assert_events("guide view", non_depth(), expected_guide)

    def check_action(action, run, expected):
        before = len(non_depth())
        run()
        assert_events(action, non_depth()[before:], expected)
        expected_guide.extend(expected)

    step = page.locator('[data-step="0"]')
    for checked in (True, False, True):
        params = {"step_id": "0", "checked": checked}
        check_action(
            f"guide step checked={checked}",
            step.check if checked else step.uncheck,
            [
                event("instruction_interaction", **params),
                event("checklist_interaction", **params),
            ],
        )
    check_action(
        "already checked step",
        step.check,
        [],
    )
    done = page.locator("#complete")
    check_action(
        "complete guide",
        done.check,
        [event("checklist_interaction", step_id="complete", checked=True), complete],
    )
    check_action(
        "uncomplete guide",
        done.uncheck,
        [event("checklist_interaction", step_id="complete", checked=False)],
    )

    def search_once():
        page.fill("#search", "debugview")
        page.wait_for_function("dataLayer.some(x=>x.event==='internal_search')")

    check_action("search", search_once, [search])
    check_action(
        "external link", lambda: click_link('a[href^="https://"]'), [external_click]
    )

    def scroll(y):
        page.evaluate(
            """y => new Promise(resolve => {
                scrollTo({top: y, behavior: 'instant'});
                requestAnimationFrame(() => requestAnimationFrame(resolve));
            })""",
            y,
        )

    scroll(10**7)
    page.wait_for_function("dataLayer.some(x=>x.percent_scrolled===90)")
    scroll(0)
    scroll(10**7)
    assert_events(
        "guide including repeat scroll",
        events(),
        expected_guide
        + [event("reading_depth", percent_scrolled=n) for n in (25, 50, 75, 90)],
    )
    rows = events()

    page.goto(base)
    click_link('a[href$="#cat-0"]')
    assert_events(
        "category navigation",
        events(),
        [
            event(
                "category_navigation", category="Analítica digital", category_id="cat-0"
            )
        ],
    )
    rows += events()

    page.goto(base + "recursos/")
    download_event = event("template_download", file_name="plan-medicion.csv")
    for clicks in (1, 2):
        click_link("a[download]")
        assert_events("template download", events(), [download_event] * clicks)
    rows += events()
    assert (
        all("googletagmanager.com/gtm.js?id=GTM-TEST" in u for u in blocked) and blocked
    )
    page.click("#preferences")
    with page.expect_navigation():
        page.click("#consent-reject")
    blocked.clear()
    page.goto(guide)
    assert not blocked and not events() and not errors, errors
    assert len({row["event"] for row in rows}) == 9
    print("Consentimiento, revocación y conteos exactos de 9 eventos aislados OK")
    # The route above aborts every external request. This matrix verifies
    # attempted loads and commands emitted by the site, not vendor cookies.
    google_url = "https://www.googletagmanager.com/gtm.js?id=GTM-TEST"
    clarity_url = "https://www.clarity.ms/tag/test"

    def assert_consent(label, analytics, clarity):
        expected = ([google_url] if analytics else []) + (
            [clarity_url] if clarity else []
        )
        assert Counter(blocked) == Counter(expected), (label, blocked, expected)
        google_commands = page.evaluate(
            """dataLayer.filter(row => row[0] === 'consent')
                .map(row => [row[1], row[2]])"""
        )
        denied = dict(
            analytics_storage="denied",
            ad_storage="denied",
            ad_user_data="denied",
            ad_personalization="denied",
        )
        final = {**denied, "analytics_storage": "granted" if analytics else "denied"}
        assert google_commands[0] == ["default", denied], (label, google_commands)
        assert google_commands[-1][1] == final, (label, google_commands)
        assert all(
            all(command[k] == "denied" for k in denied if k != "analytics_storage")
            for _, command in google_commands
        ), (label, google_commands)
        clarity_commands = page.evaluate(
            "Array.from(window.clarity?.q ?? [], args => Array.from(args))"
        )
        assert clarity_commands == (
            [["consentv2", {"ad_Storage": "denied", "analytics_Storage": "granted"}]]
            if clarity
            else []
        ), (label, clarity_commands)
        if not analytics:
            assert not events(), (label, events())
        assert not errors, (label, errors)

    def persist_consent(label, analytics, clarity):
        blocked.clear()
        page.reload(wait_until="load")
        assert_consent(label + " after reload", analytics, clarity)

    def set_consent(analytics, clarity, *, reloads):
        page.click("#preferences")
        page.locator("#allow-analytics").set_checked(analytics)
        page.locator("#allow-clarity").set_checked(clarity)
        if reloads:
            with page.expect_navigation(wait_until="load"):
                page.click("#consent-save")
        else:
            page.click("#consent-save")
            # The asynchronous scripts have either been aborted by the route
            # or finished by the time this document is network-idle.
            page.wait_for_load_state("networkidle")

    assert_consent("reject both", False, False)
    blocked.clear()
    set_consent(False, True, reloads=False)
    assert_consent("accept only Clarity", False, True)
    persist_consent("only Clarity", False, True)

    blocked.clear()
    set_consent(True, True, reloads=False)
    assert blocked == [google_url], blocked  # Clarity was already loaded.
    persist_consent("both enabled", True, True)

    blocked.clear()
    set_consent(False, True, reloads=True)
    assert_consent("withdraw Google only", False, True)
    persist_consent("withdraw Google only", False, True)

    blocked.clear()
    set_consent(True, True, reloads=False)
    assert blocked == [google_url], blocked
    persist_consent("both enabled again", True, True)

    blocked.clear()
    set_consent(True, False, reloads=True)
    assert_consent("withdraw Clarity only", True, False)
    persist_consent("withdraw Clarity only", True, False)

    blocked.clear()
    set_consent(True, True, reloads=False)
    assert blocked == [clarity_url], blocked
    persist_consent("both enabled before rejecting", True, True)

    # An already open tab must stop emitting when consent is withdrawn elsewhere.
    other = ctx.new_page()
    blocked.clear()
    other.goto(guide, wait_until="load")
    assert Counter(blocked) == Counter([google_url, clarity_url]), blocked
    assert other.evaluate("dataLayer.some(row => row.event === 'guide_view')")
    blocked.clear()
    with other.expect_navigation(wait_until="load"):
        set_consent(False, False, reloads=True)
    assert_consent("withdraw both", False, False)
    other.locator('[data-step="0"]').uncheck()
    other.locator('[data-step="0"]').check()
    assert not other.evaluate("dataLayer.some(row => row.event)"), "stale consent in second tab"
    assert not blocked, blocked
    other.close()
    persist_consent("withdraw both", False, False)
    print("Matriz aislada: rechazo, permisos independientes y retirada verificados")
    # The auditor must never contact Google until the user submits a public URL.
    ctx.close()
    audit_ctx = b.new_context(viewport={"width": 390, "height": 844})
    audit_page = audit_ctx.new_page()
    audit_page.set_default_timeout(5000)
    audit_requests = []
    request_status = 200
    fixture = {
        "finalDisplayedUrl": "https://www.indicabi.cl/",
        "configSettings": {"formFactor": "mobile"},
        "categories": {
            "performance": {"score": 0.68, "auditRefs": [
                {"id": "size", "weight": 10}, {"id": "skip", "weight": 0}
            ]},
            "seo": {"score": 0.91, "auditRefs": [{"id": "head", "weight": 5}]},
        },
        "audits": {
            "size": {"score": 0.3, "title": "<img src=x onerror=alert(1)>",
                     "displayValue": "Diagnóstico de prueba"},
            "head": {"score": 0, "title": "Revisar título"},
            "skip": {"score": 0, "title": "Sin ponderación"},
        }
    }

    def audit_route(route):
        url = route.request.url
        if url.startswith(base):
            route.continue_()
        elif url.startswith("https://www.googleapis.com/pagespeedonline/v5/runPagespeed?"):
            audit_requests.append(url)
            route.fulfill(status=request_status, headers={
                "Access-Control-Allow-Origin": "*",
                "Content-Type": "application/json",
            }, body=json.dumps({"lighthouseResult": fixture}))
        else:
            raise AssertionError(f"Unexpected external request from auditor: {url}")

    audit_ctx.route("**/*", audit_route)
    audit_page.goto(base + "auditoria/")
    assert audit_page.get_by_role("heading", name="Auditá una página por su URL").is_visible()
    assert not audit_requests
    for invalid_url in ("http://localhost/", "http://127.0.0.1/", "http://[::1]/",
                        "https://equipo.local/", "https://usuario@indicabi.cl/",
                        "javascript:alert(1)"):
        audit_page.locator("#audit-url").fill(invalid_url)
        audit_page.locator("#audit-submit").click()
        assert audit_page.locator("#audit-error").is_visible()
        assert not audit_requests
    audit_page.locator("#audit-url").fill("www.indicabi.cl/?private=remove#token")
    audit_page.locator("#audit-submit").click()
    audit_page.locator("#audit-result").wait_for()
    args = parse_qs(urlsplit(audit_requests[-1]).query)
    assert args["url"] == ["https://www.indicabi.cl/"] and "key" not in args
    assert args["strategy"] == ["mobile"]
    assert set(args["category"]) == {"performance", "accessibility", "seo"}
    assert audit_page.locator("#audit-scores dd").all_inner_texts() == [
        "68 de 100", "No disponible", "91 de 100"
    ]
    assert audit_page.locator("#audit-tips li").count() == 2
    assert "<img" in audit_page.locator("#audit-tips").inner_text()
    assert audit_page.locator("#audit-tips img").count() == 0
    assert audit_page.locator("#audit-result-title").evaluate("el => el === document.activeElement")
    assert audit_page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert audit_page.evaluate("localStorage.length") == 0

    request_status = 429
    audit_page.locator("#audit-device").select_option("desktop")
    audit_page.locator("#audit-submit").click()
    audit_page.locator("#audit-error").wait_for()
    assert "cupo" in audit_page.locator("#audit-error").inner_text()
    assert not audit_page.locator("#audit-result").is_visible()
    assert audit_page.locator("#audit-open-google").is_visible()
    assert parse_qs(urlsplit(audit_requests[-1]).query)["strategy"] == ["desktop"]

    audit_page.locator("#audit-import").set_input_files({
        "name": "lighthouse.json",
        "mimeType": "application/json",
        "buffer": json.dumps(fixture).encode(),
    })
    audit_page.locator("#audit-result").wait_for()
    assert "importado" in audit_page.locator("#audit-scope").inner_text()
    assert len(audit_requests) == 2
    audit_page.locator("#audit-import").set_input_files({
        "name": "bad.json", "mimeType": "application/json", "buffer": b"{}",
    })
    audit_page.locator("#audit-error").wait_for()
    assert not audit_page.locator("#audit-result").is_visible()
    assert len(audit_requests) == 2
    audit_ctx.close()
    print("Auditor por URL: parámetros, resultados, cuota e importación aislada OK")
    b.close()
srv.shutdown()
