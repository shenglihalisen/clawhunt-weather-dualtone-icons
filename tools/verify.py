#!/usr/bin/env python
"""Reproducible acceptance harness for the celestial-icon-system task package.

Pure Python stdlib for icon-geometry recomputation; Pillow + websocket-client +
Chromium for deterministic headless-browser checks (CDP with exact viewports).

    python tools/verify.py
"""
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL = os.path.join(ROOT, "solution")
DATA = os.path.join(ROOT, "inputs", "data")
DESIGN = os.path.join(ROOT, "inputs", "design")
EVID = os.path.join(ROOT, "evidence")
PORT = 8167
G = 24
STROKE = 1.5
PADDING = 2
GROUPS = ["晴空", "云层", "降水", "风雪"]
ROLES = {"p", "s", "a", "d"}
PALETTE = {
    "dark": {"bg": "#0e1726", "panel": "#16233a", "primary": "#bcd8f5", "secondary": "#6f92ba", "accent": "#ffcf6b", "grid": "#29405e"},
    "light": {"bg": "#f2f7fc", "panel": "#ffffff", "primary": "#2a5b8a", "secondary": "#7ba3c7", "accent": "#e89b22", "grid": "#d7e5f2"},
}
REQUIRED = [
    "README.md", "LICENSE", "PROVENANCE.md", "rubric.md", "verification-evidence.json",
    "task/brief.md", "inputs/data/icons.json", "inputs/design/spec.md", "inputs/design/reference.png",
    "solution/README.md", "solution/index.html", "solution/styles.css", "solution/data.js", "solution/app.js",
    "tools/gen_icons.py", "tools/build_data_js.py", "tools/capture_reference.py", "tools/verify.py",
    "evidence/shot_390.png", "evidence/shot_768.png", "evidence/shot_1440.png",
]

results = []


def check(name, ok, detail=""):
    results.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)[:200]) if detail and not ok else ""))
    return bool(ok)


def serve(directory, port):
    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=directory, **kw)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


class Browser:
    def __init__(self, profile):
        self.edge = os.environ.get("VERIFY_BROWSER") or self._find_browser()
        self.port = 9410 + (os.getpid() % 150)
        self.profile = profile
        self.proc = subprocess.Popen(
            [self.edge, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
             "--remote-allow-origins=*", f"--remote-debugging-port={self.port}",
             f"--user-data-dir={profile}", "--window-size=1440,900", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        info = None
        for _ in range(150):
            try:
                info = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/version", timeout=1).read())
                break
            except Exception:
                time.sleep(0.2)
        if not info:
            raise RuntimeError("headless browser did not start: " + self.edge)
        import websocket
        self.ws = websocket.create_connection(info["webSocketDebuggerUrl"], timeout=60)
        self.n = 0
        t = self._send("Target.createTarget", {"url": "about:blank"})
        self.session = self._send("Target.attachToTarget", {"targetId": t["targetId"], "flatten": True})["sessionId"]
        self._send("Page.enable", session=self.session)
        self._send("Runtime.enable", session=self.session)
        self._send("Page.addScriptToEvaluateOnNewDocument",
                   {"source": "window.__consoleErrors=0;window.addEventListener('error',function(){window.__consoleErrors++;});"},
                   session=self.session)

    @staticmethod
    def _find_browser():
        cands = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
        for c in cands:
            if os.path.exists(c):
                return c
        for n in ("msedge", "chrome", "chromium", "chromium-browser", "google-chrome"):
            p = shutil.which(n)
            if p:
                return p
        raise RuntimeError("no Chromium-based browser found; set VERIFY_BROWSER")

    def _send(self, method, params=None, session=None):
        self.n += 1
        msg = {"id": self.n, "method": method, "params": params or {}}
        if session:
            msg["sessionId"] = session
        self.ws.send(json.dumps(msg))
        deadline = time.time() + 60
        while time.time() < deadline:
            resp = json.loads(self.ws.recv())
            if resp.get("id") == self.n:
                if "error" in resp:
                    raise RuntimeError(f"{method}: {resp['error']}")
                return resp.get("result", {})
        raise RuntimeError("CDP timeout: " + method)

    def viewport(self, w, h):
        self._send("Emulation.setDeviceMetricsOverride",
                   {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": False}, session=self.session)

    def go(self, url, settle=0.35):
        self._send("Page.navigate", {"url": url}, session=self.session)
        time.sleep(settle)
        self.wait_for("document.readyState === 'complete' && !!window.__app", 8.0)

    def wait_for(self, expr, timeout=6.0):
        end = time.time() + timeout
        while time.time() < end:
            try:
                if self.ev("(function(){try{return !!(" + expr + ");}catch(e){return false;}})()"):
                    return True
            except Exception:
                pass
            time.sleep(0.1)
        raise RuntimeError("wait_for timeout: " + expr)

    def ev(self, expr):
        r = self._send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True}, session=self.session)
        if "exceptionDetails" in r:
            raise RuntimeError("JS exception: " + json.dumps(r["exceptionDetails"], ensure_ascii=False)[:400])
        return r.get("result", {}).get("value")

    def shot(self, path, full=False):
        params = {"format": "png", "captureBeyondViewport": bool(full)}
        if full:
            params["clip"] = {"x": 0, "y": 0, "width": 1440, "height": 900, "scale": 1}
        data = self._send("Page.captureScreenshot", params, session=self.session)["data"]
        with open(path, "wb") as f:
            f.write(base64.b64decode(data))
        return hashlib.sha256(base64.b64decode(data)).hexdigest()

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass
        try:
            self.proc.terminate()
            self.proc.wait(timeout=5)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass


def nums(s):
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)]


def fnv1a(s):
    h = 0x811C9DC5
    for ch in s:
        h ^= ord(ch)
        h = (h * 0x01000193) & 0xFFFFFFFF
    return "%08x" % h


def role_color(role, theme):
    pal = PALETTE[theme]
    return {"p": pal["primary"], "s": pal["secondary"], "a": pal["accent"], "d": pal["accent"]}[role]


def prim_markup(p, theme, stroke):
    col = role_color(p["r"], theme)
    common = 'stroke="%s" stroke-width="%s"' % (col, stroke)
    fill = 'fill="%s"' % col if p["r"] == "d" else ('fill="%s" fill-opacity="0.28"' % col if p["r"] == "a" else 'fill="none"')
    t = p["t"]
    if t == "line":
        return '<line x1="%s" y1="%s" x2="%s" y2="%s" %s/>' % (p["x1"], p["y1"], p["x2"], p["y2"], common)
    if t == "circle":
        return '<circle cx="%s" cy="%s" r="%s" %s %s/>' % (p["cx"], p["cy"], p["rad"], common, fill)
    if t == "ellipse":
        return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" %s %s/>' % (p["cx"], p["cy"], p["rx"], p["ry"], common, fill)
    if t == "rect":
        return '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" %s %s/>' % (p["x"], p["y"], p["w"], p["h"], p["rx"], common, fill)
    if t == "path":
        return '<path d="%s" %s %s/>' % (p["d"], common, fill)
    return ""


def body_of(ic, theme, stroke):
    return "".join(prim_markup(p, theme, stroke) for p in ic["prims"])


def svg_of(ic, theme="dark", stroke=STROKE, size=24):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
            'fill="none" stroke-linecap="round" stroke-linejoin="round">%s</svg>'
            % (G, G, size, size, body_of(ic, theme, stroke)))


def sprite_of(icons):
    return ('<svg xmlns="http://www.w3.org/2000/svg" style="display:none">\n' +
            "\n".join('  <symbol id="ico-%s" viewBox="0 0 %d %d">%s</symbol>'
                      % (ic["id"], G, G, body_of(ic, "dark", STROKE)) for ic in icons) +
            "\n</svg>\n")


def agg_hash(spec, state):
    payload = ";".join(ic["id"] + ":" + "|".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in ic["prims"]) for ic in spec["icons"])
    return fnv1a(payload + "|%s|%s|%s|%s|%s" % (state["size"], state["stroke"], state["theme"], state["group"], state["q"]))


def similarity(a, b):
    from PIL import Image, ImageChops
    ia = Image.open(a).convert("RGB")
    ib = Image.open(b).convert("RGB")
    if ia.size != ib.size:
        return 0.0, "size mismatch %s vs %s" % (ia.size, ib.size)
    diff = ImageChops.difference(ia, ib).convert("L")
    hist = diff.histogram()
    bad = sum(hist[13:])
    total = ia.size[0] * ia.size[1]
    return 1.0 - bad / float(total), "mismatch_pixels=%d/%d" % (bad, total)


def main():
    spec = json.load(open(os.path.join(DATA, "icons.json"), encoding="utf-8"))
    icons = spec["icons"]

    # --- 1. package files ---
    for rel in REQUIRED:
        check("file " + rel, os.path.exists(os.path.join(ROOT, rel)))

    # --- 2. spec invariants ---
    check("spec grid == 24", spec["grid"] == G, spec["grid"])
    check("spec stroke == 1.5", spec["stroke"] == STROKE, spec["stroke"])
    check("spec linecap/linejoin == round", spec["linecap"] == "round" and spec["linejoin"] == "round")
    check("spec padding == 2", spec["padding"] == PADDING, spec["padding"])
    check("spec groups == 4", spec["groups"] == GROUPS, spec["groups"])
    check("icon count == 24", len(icons) == 24, len(icons))
    check("icon ids unique", len({i["id"] for i in icons}) == len(icons))
    check("icon names unique", len({i["name"] for i in icons}) == len(icons))
    for g in GROUPS:
        check("group %s has 6 icons" % g, sum(1 for i in icons if i["group"] == g) == 6)

    coord_ok = True
    coords_checked = 0
    roles_ok = True
    types_ok = True
    path_ok = True
    for ic in icons:
        for p in ic["prims"]:
            if p["r"] not in ROLES:
                roles_ok = False
            if p["t"] not in ("line", "circle", "ellipse", "rect", "path"):
                types_ok = False
            if p["t"] == "path" and not re.match(r"^[MLCAQZ0-9.,\s-]+$", p["d"]):
                path_ok = False
            vals = nums(json.dumps(p)) if p["t"] == "path" else [v for k, v in p.items() if isinstance(v, (int, float))]
            coords_checked += len(vals)
            if any(v < 0 or v > G for v in vals):
                coord_ok = False
    check("all primitive roles valid", roles_ok)
    check("all primitive types valid", types_ok)
    check("all path commands valid", path_ok)
    check("all %d numeric coordinates inside 0..24 grid" % coords_checked, coord_ok)
    check("every icon has 3..6 primitives", all(3 <= len(i["prims"]) <= 6 for i in icons),
          {i["id"]: len(i["prims"]) for i in icons})

    # --- 3. data.js sync & offline ---
    js = open(os.path.join(SOL, "data.js"), encoding="utf-8").read()
    m = re.search(r"window\.ICON_SPEC = (\{.*\});", js, re.S)
    check("solution/data.js parses", bool(m))
    embedded = json.loads(m.group(1)) if m else {}
    check("data.js == icons.json", embedded == spec)
    src_all = "".join(open(os.path.join(SOL, f), encoding="utf-8").read()
                      for f in ("index.html", "styles.css", "data.js", "app.js"))
    ext = re.findall(r"https?://[^\s\"'<>]+", src_all)
    check("no external http(s) URLs except SVG xmlns", all(u == "http://www.w3.org/2000/svg" for u in ext), ext)

    # --- 4. browser checks ---
    srv = serve(SOL, PORT)
    prof = tempfile.mkdtemp(prefix="weather_verify_")
    br = None
    try:
        br = Browser(prof)
        url = "http://127.0.0.1:%d/index.html" % PORT
        br.viewport(1440, 900)
        br.go(url)
        check("browser: 24 cards rendered", br.ev("document.querySelectorAll('.card').length") == 24)
        check("browser: initial state", br.ev("window.__app.state().size") == 32 and
              br.ev("window.__app.state().stroke") == 1.5 and br.ev("window.__app.state().theme") == "dark")
        check("browser: aggHash matches Python", br.ev("window.__app.aggHash()") == agg_hash(spec, br.ev("window.__app.state()")))

        # deterministic screenshot of reference state
        ref_sha = br.shot(os.path.join(EVID, "shot_1440.png"))
        ref_png = os.path.join(DESIGN, "reference.png")
        sim, detail = similarity(ref_png, os.path.join(EVID, "shot_1440.png"))
        check("reference.png similarity >= 0.985", sim >= 0.985, "%.4f %s" % (sim, detail))

        # search
        br.ev("window.__app.set('q','雷暴')")
        check("search '雷暴' -> 1 card (thunder)", br.ev("document.querySelectorAll('.card').length") == 1 and
              br.ev("document.querySelector('.card').dataset.id") == "thunder")
        br.ev("window.__app.set('q','')")
        # group
        br.ev("window.__app.set('group','降水')")
        check("group '降水' -> 6 cards", br.ev("document.querySelectorAll('.card').length") == 6)
        br.ev("window.__app.set('group','全部')")
        # size / stroke / theme / guides
        br.ev("window.__app.set('size',64)")
        check("size 64 -> svg width 64", br.ev("document.querySelector('.card svg').getAttribute('width')") == "64")
        br.ev("window.__app.set('stroke',2)")
        check("stroke 2 -> stroke-width 2", br.ev("document.querySelector('.card svg line, .card svg path, .card svg circle').getAttribute('stroke-width')") == "2")
        br.ev("window.__app.set('theme','light')")
        check("theme light -> body attr + primary color", br.ev("document.body.dataset.theme") == "light" and
              br.ev("Array.from(document.querySelectorAll('.card svg [stroke]')).some(function(e){return e.getAttribute('stroke')==='%s';})" % PALETTE["light"]["primary"]))
        br.ev("window.__app.set('guides',true)")
        check("guides -> construction overlay", br.ev("!!document.querySelector('#stage svg.guides')"))
        br.ev("window.__app.set('guides',false); window.__app.set('size',32); window.__app.set('stroke',1.5); window.__app.set('theme','dark')")

        # selection / inspector / copy
        br.ev("document.querySelector('[data-id=\"thunder\"]').click()")
        check("click card -> inspector name", br.ev("document.getElementById('detail-name').textContent") == "雷暴")
        thunder = next(i for i in icons if i["id"] == "thunder")
        check("inspector code == Python svg_of(thunder)", br.ev("document.getElementById('code').textContent") == svg_of(thunder))
        br.ev("document.getElementById('btn-copy').click()")
        check("copy SVG == Python svg_of(thunder)", br.ev("window.__lastCopied") == svg_of(thunder))

        # keyboard selection
        br.ev("document.querySelector('[data-id=\"snow\"]').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}))")
        check("keyboard Enter selects snow", br.ev("window.__app.state().selected") == "snow")

        # sprite & JSON export
        br.ev("document.getElementById('btn-sprite').click()")
        check("sprite export == Python recomputation", br.ev("document.getElementById('export-out').value") == sprite_of(icons))
        check("sprite has 24 symbols", br.ev("(document.getElementById('export-out').value.match(/<symbol /g)||[]).length") == 24)
        br.ev("document.getElementById('btn-json').click()")
        ex = json.loads(br.ev("document.getElementById('export-out').value"))
        check("JSON export has 24 icons", len(ex["icons"]) == 24 and ex["system"] == "weather-dualtone-icons")
        br.ev("document.getElementById('btn-close-export').click()")

        # determinism: same state on a fresh navigation
        br.go(url)
        sha2 = br.shot(os.path.join(EVID, "determinism_t.png"))
        check("determinism: identical SHA-256 after reload", sha2 == ref_sha, sha2[:16])

        # viewports
        for w in (390, 768, 1440):
            br.viewport(w, 900)
            time.sleep(0.15)
            dims = br.ev("({sw:document.documentElement.scrollWidth,iw:window.innerWidth})")
            check("viewport %d no horizontal overflow" % w, dims["sw"] <= dims["iw"], dims)
            if w != 1440:
                br.shot(os.path.join(EVID, "shot_%d.png" % w))

        # console errors / external requests
        check("console error count == 0", br.ev("window.__consoleErrors || 0") == 0)
        resources = br.ev("performance.getEntriesByType('resource').map(function(r){return r.name;})")
        check("all loaded resources local (no external hosts)",
              all(r.startswith("http://127.0.0.1:%d/" % PORT) for r in resources), resources)

        # ---- round-2 additions: accessibility, reduced motion, docs, edge ----
        css_txt = open(os.path.join(ROOT, "solution", "styles.css"), encoding="utf-8").read()
        rd_txt = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
        check("a11y: CSS defines :focus-visible styles", ":focus-visible" in css_txt)
        check("a11y: CSS honours prefers-reduced-motion", "prefers-reduced-motion" in css_txt)
        check("a11y: page exposes keyboard-focusable controls", br.ev("document.querySelectorAll('button, a[href], input, select, textarea, [tabindex]').length") > 0)
        check("docs: README embeds a screenshot", "![" in rd_txt and "evidence/" in rd_txt)
        check("docs: README has a known-limits section", "已知边界" in rd_txt)


        # ---- round-3 additions: markup hygiene, tab order, numeric stability ----
        html_txt = open(os.path.join(ROOT, "solution", "index.html"), encoding="utf-8").read()
        check("markup: <html lang> and viewport meta present", ("lang=\"zh-CN\"" in html_txt) and ("name=\"viewport\"" in html_txt))
        check("markup: no inline onclick handlers", "onclick=" not in html_txt)
        check("a11y: every control stays in the tab order", br.ev("Array.prototype.every.call(document.querySelectorAll('button, a[href], input, select'), function (el) { return el.tabIndex >= 0; })"))

    finally:
        if br:
            br.close()
        srv.shutdown()
        shutil.rmtree(prof, ignore_errors=True)

    passed = sum(1 for r in results if r["ok"])
    summary = {"summary": "ALL CHECKS PASSED (%d/%d)" % (passed, len(results)) if passed == len(results)
               else "FAILED (%d/%d)" % (passed, len(results)),
               "checks": results, "reference_similarity": round(sim, 4),
               "determinism_sha256": ref_sha, "agg_hash": agg_hash(spec, {"size": 32, "stroke": 1.5, "theme": "dark", "group": "全部", "q": ""})}
    with open(os.path.join(ROOT, "verification-evidence.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(summary["summary"])
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
