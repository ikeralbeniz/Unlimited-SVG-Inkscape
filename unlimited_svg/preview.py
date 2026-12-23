"""Live preview of a generation in the web browser.

Inkscape only gets the result when the extension finishes, so while the model
writes the SVG the extension serves a small page on 127.0.0.1 that shows the
source image next to the SVG received so far, refreshed every 1.5 seconds.
The server lives in a thread of the extension process and stops with it.
"""
import functools
import html
import io
import json
import os
import shutil
import tempfile
import threading
import time
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from i18n import _

UPDATE_EVERY = 1.5          # seconds between rewrites of the partial SVG
FINAL_GRACE = 2.0           # let the page fetch the final state before the server stops


def repair_svg(svg_text):
    """Turn a partial SVG into one a browser can display (closes open tags)."""
    from lxml import etree
    start = svg_text.find("<svg")
    if start < 0:
        return None
    parser = etree.XMLParser(recover=True, huge_tree=True)
    import hf_client
    text = hf_client.close_partial_svg(svg_text[start:])
    root = etree.fromstring(text.encode("utf-8"), parser)
    if root is None:
        return None
    if not root.tag.startswith("{"):
        for el in root.iter():
            if isinstance(el.tag, str) and not el.tag.startswith("{"):
                el.tag = "{http://www.w3.org/2000/svg}" + el.tag
    return etree.tostring(root)


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):        # Inkscape would show stderr as an error
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>
  body {{ font: 14px -apple-system, system-ui, "Segoe UI", sans-serif; margin: 0;
         background: #1e1e1e; color: #eee; }}
  header {{ padding: 14px 18px; display: flex; gap: 18px; align-items: baseline; flex-wrap: wrap; }}
  header strong {{ font-size: 16px; }}
  #state {{ font-weight: 600; }}
  #info {{ color: #aaa; }}
  .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; padding: 0 18px 18px; }}
  .cap {{ color: #aaa; margin: 0 0 6px; }}
  figure {{ margin: 0; background: #7f7f7f; aspect-ratio: 1 / 1; border-radius: 6px;
           overflow: hidden; display: flex; align-items: center; justify-content: center; }}
  figure img {{ width: 100%; height: 100%; object-fit: contain; }}
</style></head>
<body>
<header><strong>{label}</strong><span id="state">{running}</span><span id="info"></span></header>
<div class="grid">
  <div><p class="cap">{original}</p><figure><img src="source.png" alt=""></figure></div>
  <div><p class="cap">{received}</p><figure><img id="svg" alt=""></figure></div>
</div>
<script>
const T = {texts};
let version = -1;
const started = Date.now();
function info(s) {{
  const kb = (s.chars / 1024).toFixed(1);
  const secs = Math.round((Date.now() - started) / 1000);
  return T.info.replace("{{kb}}", kb).replace("{{secs}}", secs);
}}
async function tick() {{
  let s;
  try {{
    s = await (await fetch("status.json?" + Date.now(), {{cache: "no-store"}})).json();
  }} catch (e) {{
    document.getElementById("state").textContent = T.lost;
    return;
  }}
  if (s.version !== version && s.has_svg) {{
    version = s.version;
    document.getElementById("svg").src = "partial.svg?" + version;
  }}
  document.getElementById("info").textContent = info(s);
  document.getElementById("state").textContent = T[s.state] + (s.message ? " " + s.message : "");
  if (s.state === "running") setTimeout(tick, 1500);
}}
tick();
</script>
</body></html>
"""


class LivePreview:
    """Serve and open the preview page; update() and finish() never raise."""

    def __init__(self, label, image_bytes, start_svg=""):
        self.ok = False
        self.version = 0
        self.last = 0.0
        self.chars = 0
        self.dir = tempfile.mkdtemp(prefix="unlimited-svg-")
        try:
            self._write_source(image_bytes)
            self._write_page(label)
            self._write_status("running", "", has_svg=False)
            handler = functools.partial(_QuietHandler, directory=self.dir)
            self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
            self.server.daemon_threads = True
            threading.Thread(target=self.server.serve_forever, daemon=True).start()
            self.url = "http://127.0.0.1:%d/index.html" % self.server.server_port
            self.ok = True
            if start_svg:
                self.update(start_svg, force=True)
            webbrowser.open(self.url)
        except Exception:
            self.ok = False

    # -- files ----------------------------------------------------------
    def _atomic(self, name, data):
        tmp = os.path.join(self.dir, name + ".tmp")
        with open(tmp, "wb") as fh:
            fh.write(data)
        os.replace(tmp, os.path.join(self.dir, name))

    def _write_source(self, image_bytes):
        from PIL import Image, ImageOps
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(image_bytes)))
        out = io.BytesIO()
        img.save(out, "PNG")
        self._atomic("source.png", out.getvalue())

    def _write_page(self, label):
        texts = {
            "running": _("Generating…"),
            "complete": _("✔ Complete. The result is now in Inkscape."),
            "incomplete": _("⚠ Incomplete. Continue it from Inkscape: select its group and "
                            "click Apply again."),
            "error": _("⚠ Stopped with an error."),
            "lost": _("The extension has finished or was stopped. Go back to Inkscape."),
            "info": _("{kb} KB received · {secs} s"),
        }
        page = PAGE.format(
            title=html.escape(_("Unlimited-SVG preview")),
            label=html.escape(label), running=html.escape(texts["running"]),
            original=html.escape(_("Original image")),
            received=html.escape(_("SVG received so far")),
            texts=json.dumps(texts, ensure_ascii=False))
        self._atomic("index.html", page.encode("utf-8"))

    def _write_status(self, state, message, has_svg=True):
        data = {"state": state, "message": message, "version": self.version,
                "chars": self.chars, "has_svg": has_svg}
        self._atomic("status.json", json.dumps(data).encode("utf-8"))

    # -- API --------------------------------------------------------------
    def update(self, svg_text, force=False):
        if not self.ok:
            return
        now = time.monotonic()
        if not force and now - self.last < UPDATE_EVERY:
            return
        self.last = now
        try:
            fixed = repair_svg(svg_text)
            self.chars = len(svg_text)
            if fixed is not None:
                self._atomic("partial.svg", fixed)
                self.version += 1
            self._write_status("running", "", has_svg=self.version > 0)
        except Exception:
            pass

    def finish(self, state, svg_text="", message=""):
        if not self.ok:
            return
        try:
            if svg_text:
                self.update(svg_text, force=True)
            self._write_status(state, message, has_svg=self.version > 0)
            time.sleep(FINAL_GRACE)
            self.server.shutdown()
            self.server.server_close()
        except Exception:
            pass
        finally:
            shutil.rmtree(self.dir, ignore_errors=True)
            self.ok = False
