"""Private, read-only Lighthouse runs for a fixed inventory of public sites."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.error import HTTPError
from urllib.parse import urlsplit, urljoin
from urllib.request import Request, urlopen

SITES = {
    "indica-bi": "https://www.indicabi.cl/",
    "analytics-desk": "https://analytics.indicabi.cl/",
    "menu-qr": "https://indicabi-menuqr.netlify.app/",
}
CATEGORIES = ("performance", "accessibility", "seo")
ROOT = Path(__file__).resolve().parents[1]
DENIED_TAGS = ["*googletagmanager.com/*", "*google-analytics.com/*", "*analytics.google.com/*",
               "*clarity.ms/*", "*doubleclick.net/*", "*facebook.net/*",
               "*vercel-insights.com/*", "*/_vercel/insights/*", "*/_vercel/speed-insights/*"]


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1 = 0
        self.canonical = False
        self.description = False

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        self.h1 += tag == "h1"
        if tag == "link" and data.get("rel", "").lower() == "canonical":
            self.canonical |= bool(data.get("href", "").strip())
        if tag == "meta" and data.get("name", "").lower() == "description":
            self.description |= bool(data.get("content", "").strip())


def get_public(url):
    request = Request(url, headers={"User-Agent": "IndicaBI-PublicSiteQA/1.0"})
    try:
        with urlopen(request, timeout=18) as response:
            if urlsplit(response.url).netloc != urlsplit(url).netloc:
                return {"status": response.status, "unexpected_redirect": True}, ""
            body = response.read(2_000_000).decode("utf-8", errors="replace")
            media = response.headers.get_content_type()
            return {"status": response.status, "type": media}, body
    except HTTPError as exc:
        return {"status": exc.code}, ""
    except (OSError, ValueError):
        return {"status": None, "error": "no se pudo verificar acceso HTTPS"}, ""


def public_checks(url):
    urls = [url, urljoin(url, "/robots.txt"), urljoin(url, "/sitemap.xml")]
    with ThreadPoolExecutor(max_workers=3) as pool:
        page, robots, sitemap = list(pool.map(get_public, urls))
    meta = Metadata()
    if page[0].get("type") == "text/html":
        meta.feed(page[1])
    return {
        "homepage": page[0],
        "metadata": {"h1": meta.h1, "canonical": meta.canonical,
                     "description": meta.description} if page[1] else None,
        "robots": robots[0],
        "sitemap": sitemap[0],
    }


def write_json(path, payload):
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    path.chmod(0o600)


def lighthouse_one(url, executable, device, destination):
    with tempfile.TemporaryDirectory(prefix="ad-lighthouse-") as temp:
        temp = Path(temp)
        env = os.environ.copy()
        flags = ["--headless", "--no-sandbox", "--disable-background-networking"]
        proxy = env.get("HTTPS_PROXY") or env.get("https_proxy")
        if proxy:
            cert = env.get("CODEX_PROXY_CERT")
            if not cert or not Path(cert).is_file() or not shutil.which("certutil"):
                return {"status": "unavailable", "reason": "el navegador no puede verificar el proxy configurado"}
            if not re.fullmatch(r"https?://[a-zA-Z0-9.\-:]+/?", proxy):
                return {"status": "unavailable", "reason": "proxy no compatible con ejecución aislada"}
            home = temp / "home"
            nss = home / ".pki" / "nssdb"
            nss.mkdir(parents=True)
            nss_data = home / ".local" / "share"
            nss_data.mkdir(parents=True)
            (nss_data / "pki").symlink_to(home / ".pki", target_is_directory=True)
            for cmd in [
                ["certutil", "-N", "--empty-password", "-d", f"sql:{nss}"],
                ["certutil", "-A", "-d", f"sql:{nss}", "-n", "Configured TLS CA", "-t", "C,,", "-i", cert],
            ]:
                subprocess.run(cmd, check=True, timeout=10, capture_output=True)
            env.update(HOME=str(home), XDG_DATA_HOME=str(nss_data))
            flags.append("--proxy-server=" + proxy)

        file = temp / "report.json"
        cmd = [executable, url, "--chrome-flags=" + " ".join(flags),
               "--only-categories=" + ",".join(CATEGORIES), "--quiet",
               "--output=json", "--output-path=" + str(file), "--max-wait-for-load=25000"]
        if device == "desktop":
            cmd.append("--preset=desktop")
        cmd += ["--blocked-url-patterns", *DENIED_TAGS]
        run = subprocess.run(cmd, timeout=100, capture_output=True, env=env)
        if run.returncode or not file.is_file():
            detail = run.stderr.decode("utf-8", errors="replace")
            token = re.search(r"net::ERR_[A-Z_]+", detail)
            return {"status": "unavailable",
                    "reason": token.group(0) if token else "Lighthouse no obtuvo un informe"}
        report = json.loads(file.read_text())
        scope = report.get("finalDisplayedUrl") or report.get("finalUrl") or ""
        if report.get("runtimeError") or urlsplit(scope).netloc != urlsplit(url).netloc:
            return {"status": "unavailable", "reason": "destino inesperado o error de Lighthouse"}
        scores = {}
        for key in CATEGORIES:
            value = report.get("categories", {}).get(key, {}).get("score")
            scores[key] = round(value * 100) if type(value) in (int, float) and 0 <= value <= 1 else None
        if not any(value is not None for value in scores.values()):
            return {"status": "unavailable", "reason": "informe sin puntajes"}
        write_json(destination, report)
        return {"status": "ok", "scores": scores, "device": device, "report": destination.name}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="carpeta privada fuera del repositorio")
    parser.add_argument("--site", action="append", choices=tuple(SITES))
    parser.add_argument("--device", default="mobile", choices=("mobile", "desktop"))
    parser.add_argument("--http-only", action="store_true")
    args = parser.parse_args()
    folder = args.output.expanduser().resolve()
    if folder == ROOT or ROOT in folder.parents:
        parser.error("Usá una carpeta de informes fuera del repositorio.")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.umask(0o077)
    executable = os.environ.get("LIGHTHOUSE_BIN") or shutil.which("lighthouse")
    summary = {"checked_at": datetime.now(timezone.utc).isoformat(), "sites": {}}
    for name in dict.fromkeys(args.site or SITES):
        url = SITES[name]
        entry = {"url": url, **public_checks(url)}
        if not args.http_only:
            if not executable or entry["homepage"].get("status") != 200:
                entry["lighthouse"] = {"status": "unavailable", "reason": "portada o ejecutable no disponible"}
            else:
                try:
                    entry["lighthouse"] = lighthouse_one(url, executable, args.device, folder / (name + ".json"))
                except (OSError, ValueError, subprocess.SubprocessError):
                    entry["lighthouse"] = {"status": "unavailable", "reason": "error de ejecución local"}
        summary["sites"][name] = entry
    write_json(folder / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
