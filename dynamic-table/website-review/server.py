"""Local review server for the website page that embeds the Dynamic Table."""

from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import re
from pathlib import Path
import tempfile
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from uuid import uuid4


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PEOPLE_BLOCK = REPO.parents[2] / "Web Content/WordPress Code Blocks/People/people-WORDPRESS-SAFE-V13-COMPLETE-PASTE.html"
COMMENTS = HERE / "comments.json"
PORT = 8771
SPOTS = {"page", "intro", "repository", "title", "language", "contributors", "portraits", "table", "full-link", "about-link", "repo-meta", "project-page", "project-banner", "research-updates", "special-model", "special-data", "hero-table-link", "research-page", "research-areas", "publication-table", "people-page", "student-biocards", "student-research-updates", "area-page"}
SURFACES = {"Website Page", "SBI Project", "Proximity Project", "Research", "People", "Lunar Project", "Home", "Opportunities", "News", "Space Security Area", "Space Sustainability Area", "Space Coordination Area", "SBI Model", "Proximity Model"}
SURFACE_GROUPS = {"SBI Project": "projects", "Proximity Project": "projects", "Lunar Project": "projects", "Space Security Area": "areas", "Space Sustainability Area": "areas", "Space Coordination Area": "areas"}
PROJECT_URLS = {
    "home": "https://espl.ae.gatech.edu/",
    "opportunities": "https://espl.ae.gatech.edu/opportunities/",
    "news": "https://espl.ae.gatech.edu/news/",
    "sbi": "https://espl.ae.gatech.edu/research/projects/sbi/",
    "proximity": "https://espl.ae.gatech.edu/research/projects/proximity/",
    "lunar": "https://espl.ae.gatech.edu/research/projects/lunar/",
    "space-security": "https://espl.ae.gatech.edu/research/areas/space-security/",
    "space-sustainability": "https://espl.ae.gatech.edu/research/areas/space-sustainability/",
    "space-coordination": "https://espl.ae.gatech.edu/research/areas/space-coordination/",
    "model-sbi": "https://espl.ae.gatech.edu/research/models/sbi/",
    "model-proximity": "https://espl.ae.gatech.edu/research/models/proximity/",
    "research": "https://espl.ae.gatech.edu/research/",
    "people": "https://espl.ae.gatech.edu/people/",
}
AREA_SLUGS = {"space-security", "space-sustainability", "space-coordination"}
SPECIAL_OUTPUT_URL = "https://thomasgroberts.github.io/proximity-viz/dynamic-table/website-review/special-output-cards.js"


def local_area_block(slug):
    block = (HERE / f"{slug}-complete-block.html").read_text(encoding="utf-8")
    return block.replace(SPECIAL_OUTPUT_URL, f"http://127.0.0.1:{PORT}/dynamic-table/website-review/special-output-cards.js").replace(
        "https://thomasgroberts.github.io/proximity-viz/dynamic-table/website-review/mini-project-authors.js",
        f"http://127.0.0.1:{PORT}/dynamic-table/website-review/mini-project-authors.js",
    )


def replace_live_area_block(html, slug):
    """Keep the WordPress theme around the exact complete block offered by Copy HTML."""
    start = html.find("<style>/* Research Area framing")
    root = html.find('id="espl-area-page"', start)
    script = html.find("<script>new Function(new TextDecoder", root)
    if min(start, root, script) < 0:
        raise ValueError(f"Could not locate the complete {slug} area block in the live page")
    end = html.find("</script>", script)
    if end < 0:
        raise ValueError(f"Could not locate the end of the {slug} area block")
    end += len("</script>")
    if html[end:end + 4] == "</p>":
        end += 4
    return html[:start] + local_area_block(slug) + html[end:]


def read_comments():
    if not COMMENTS.exists():
        return []
    return json.loads(COMMENTS.read_text(encoding="utf-8")).get("comments", [])


def write_comments(comments):
    payload = {"schema": "espl-website-review-v1", "comments": comments}
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=HERE, prefix=".website-comments-", delete=False) as temporary:
        json.dump(payload, temporary, ensure_ascii=False, indent=2)
        temporary.write("\n")
        name = temporary.name
    Path(name).replace(COMMENTS)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(REPO), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def respond(self, status, payload):
        encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        if urlsplit(self.path).path == "/api/people-wordpress":
            markup = PEOPLE_BLOCK.read_text(encoding="utf-8") + "\n" + (HERE / "people-page-embed-snippet.html").read_text(encoding="utf-8")
            encoded = markup.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)
            return
        if self.path == "/api/website-comments":
            return self.respond(200, {"schema": "espl-website-review-v1", "comments": read_comments()})
        path = urlsplit(self.path).path
        scene_source = re.fullmatch(r"/api/home-project-source/(sbi|proximity|lunar)/?", path)
        if scene_source:
            slug = scene_source.group(1)
            request = Request(PROJECT_URLS[slug], headers={"User-Agent": "Mozilla/5.0 (ESPL local design review)"})
            try:
                with urlopen(request, timeout=10) as source:
                    body = source.read()
            except Exception as error:
                return self.send_error(502, f"Project banner source unavailable: {error}")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path.startswith("/api/project-preview/"):
            slug = path.rsplit("/", 1)[-1]
            if slug not in PROJECT_URLS:
                return self.send_error(404, "Unknown project preview")
            if slug == "home":
                block = (HERE / "home-complete-block.html").read_text(encoding="utf-8")
                # The Home block depends on the WordPress theme's typography,
                # page width, and section spacing. Review it inside the live
                # page shell, replacing only that page's Custom HTML block.
                request = Request(PROJECT_URLS["home"], headers={"User-Agent": "Mozilla/5.0 (ESPL local design review)"})
                try:
                    with urlopen(request, timeout=10) as source:
                        html = source.read().decode("utf-8", "replace")
                except Exception as error:
                    return self.send_error(502, f"Live Home page unavailable: {error}")
                marker = html.find("<!-- ESPL homepage · complete Custom HTML block")
                start = html.rfind("<p>", 0, marker)
                end = html.find("</div><!-- .entry-content -->", marker)
                if min(marker, start, end) < 0:
                    return self.send_error(502, "Could not locate the Home Custom HTML block in the live page")
                # The art adapter should keep the production page URL for
                # relative scene assets. Only its project-page fetch goes
                # through this same-origin preview proxy.
                scene_proxy = f'''<script>
window.ESPL_PROJECT_PAGE_BASE="https://espl.ae.gatech.edu/research/projects/";
{{const nativeFetch=window.fetch.bind(window);
window.fetch=(input,options)=>{{
  const url=typeof input==="string"?input:input?.url;
  const scene=/^https:\\/\\/espl\\.ae\\.gatech\\.edu\\/research\\/projects\\/(sbi|proximity|lunar)\\/$/.exec(url||"");
  return scene?nativeFetch(window.location.origin+"/api/home-project-source/"+scene[1]+"/",options):nativeFetch(input,options);
}};}}
</script>'''
                html = html[:start] + scene_proxy + block + "\n" + html[end:]
                html = html.replace("<head>", '<head><base href="https://espl.ae.gatech.edu/">', 1)
                encoded = html.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)
                return
            if slug == "model-proximity":
                block = (HERE / "model-proximity-complete-block.html").read_text(encoding="utf-8")
                html = '<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{height:100%;margin:0}#espl-proximity-model{height:100vh!important}</style></head><body>' + block + '</body></html>'
                encoded = html.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)
                return
            if slug == "people":
                # Show the current editable People block, including its location map,
                # before that block has been copied into WordPress.
                block = (HERE / "people-complete-block.html").read_text(encoding="utf-8")
                block = block.replace(
                    "https://thomasgroberts.github.io/proximity-viz/dynamic-table/website-review/people-page-updates.js",
                    f"http://127.0.0.1:{PORT}/dynamic-table/website-review/people-page-updates.js",
                )
                block = block.replace(
                    "https://thomasgroberts.github.io/proximity-viz/dynamic-table/website-review/special-output-cards.js",
                    f"http://127.0.0.1:{PORT}/dynamic-table/website-review/special-output-cards.js",
                )
                block = block.replace(
                    "https://thomasgroberts.github.io/proximity-viz/dynamic-table/website-review/mini-project-authors.js",
                    f"http://127.0.0.1:{PORT}/dynamic-table/website-review/mini-project-authors.js",
                )
                html = '<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><base href="https://espl.ae.gatech.edu/"></head><body>' + block + '</body></html>'
                encoded = html.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)
                return
            try:
                request = Request(PROJECT_URLS[slug], headers={"User-Agent": "Mozilla/5.0 (ESPL local design review)"})
                deadline = time.monotonic() + 8
                chunks = []
                with urlopen(request, timeout=4) as source:
                    while chunk := source.read(65536):
                        chunks.append(chunk)
                        if time.monotonic() > deadline:
                            raise TimeoutError("Live project page exceeded the preview time limit")
                html = b"".join(chunks).decode("utf-8", "replace")
                html = html.replace("<head>", '<head><base href="https://espl.ae.gatech.edu/">', 1)
                if slug in AREA_SLUGS:
                    html = replace_live_area_block(html, slug)
                addon = ""
                if slug in {"sbi", "proximity", "lunar"}:
                    local_script = f'http://127.0.0.1:{PORT}/dynamic-table/website-review/project-page-updates.js?v=25'
                    html, replaced = re.subn(
                        r'https://thomasgroberts\.github\.io/proximity-viz/dynamic-table/website-review/project-page-updates\.js(?:\?v=\d+)?',
                        local_script, html,
                    )
                    if not replaced:
                        addon += f'<script src="{local_script}" data-espl-project="{slug}"></script>'
                if slug == "research":
                    addon += f'<script src="http://127.0.0.1:{PORT}/dynamic-table/website-review/research-page-updates.js?v=9"></script>'
                if slug in {"research", "sbi", "proximity", "lunar"}:
                    addon += f'<script src="http://127.0.0.1:{PORT}/dynamic-table/website-review/mini-project-authors.js?v=1"></script>'
                if slug == "lunar":
                    local_block = (HERE / "lunar-project-embed-snippet.html").read_text(encoding="utf-8")
                    addon += "<style>" + local_block.split("<style>", 1)[1].split("</style>", 1)[0] + "</style>"
                if slug in {"proximity", "lunar"}:
                    addon += f'<script src="http://127.0.0.1:{PORT}/dynamic-table/website-review/project-news-controls.js?v=2"></script>'
                html = html.replace("</body>", addon + "</body>", 1)
                encoded = html.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)
            except Exception as error:
                # Keep the review pane usable while the lab site is temporarily unavailable.
                fallback = HERE / f"{slug}-complete-block.html"
                if not fallback.exists():
                    self.send_error(502, f"Could not load live project page: {error}")
                    return
                block = fallback.read_text(encoding="utf-8")
                for script_name in ("project-page-updates.js", "project-news-controls.js", "special-output-cards.js", "mini-project-authors.js"):
                    block = block.replace(
                        f"https://thomasgroberts.github.io/proximity-viz/dynamic-table/website-review/{script_name}",
                        f"http://127.0.0.1:{PORT}/dynamic-table/website-review/{script_name}",
                    )
                html = '<!doctype html><html><head><base href="https://espl.ae.gatech.edu/"></head><body>' + block + '</body></html>'
                encoded = html.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("X-Review-Source", "local-block-fallback")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)
            return
        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/website-comments":
            return self.respond(404, {"error": "Unknown endpoint"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 16384:
                raise ValueError("Invalid request size")
            request = json.loads(self.rfile.read(length))
            comments = read_comments()
            action = request.get("action")
            if action == "add":
                spot = str(request.get("spot", ""))
                surface = str(request.get("surface", "Website Page"))
                sister_group = str(request.get("sisterGroup", ""))
                text = str(request.get("text", "")).strip()
                x, y = float(request.get("x", -1)), float(request.get("y", -1))
                if spot not in SPOTS or surface not in SURFACES or not text or len(text) > 4000 or not (0 <= x <= 1 and 0 <= y <= 1):
                    raise ValueError("Invalid comment or location")
                if sister_group and sister_group != SURFACE_GROUPS.get(surface):
                    raise ValueError("Invalid sister page scope")
                comments.append({
                    "id": uuid4().hex,
                    "surface": surface,
                    "spot": spot,
                    "x": x,
                    "y": y,
                    "text": text,
                    **({"sisterGroup": sister_group} if sister_group else {}),
                    "createdAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                })
            elif action == "update":
                text = str(request.get("text", "")).strip()
                if not text or len(text) > 4000:
                    raise ValueError("Invalid comment text")
                item = next((item for item in comments if item.get("id") == request.get("id")), None)
                if item is None:
                    raise ValueError("Comment not found")
                item["text"] = text
                sister_group = str(request.get("sisterGroup", ""))
                if sister_group and sister_group != SURFACE_GROUPS.get(item.get("surface")):
                    raise ValueError("Invalid sister page scope")
                if sister_group:
                    item["sisterGroup"] = sister_group
                else:
                    item.pop("sisterGroup", None)
                item["updatedAt"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            elif action == "delete":
                comments = [item for item in comments if item.get("id") != request.get("id")]
            else:
                raise ValueError("Unknown comment action")
            write_comments(comments)
            return self.respond(200, {"schema": "espl-website-review-v1", "comments": comments})
        except (ValueError, TypeError, json.JSONDecodeError) as error:
            return self.respond(400, {"error": str(error)})


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Website review ready at http://127.0.0.1:{PORT}/dynamic-table/website-review/", flush=True)
    server.serve_forever()
