#!/usr/bin/env python3
"""Client for the Unlimited-SVG Hugging Face Space (Gradio API).

Standard library only, plus Pillow for preparing the image (Inkscape ships it).
Also usable from the terminal:

    python3 hf_client.py image.png output.svg [--temperature 0.2] [--whoami]
"""
import io
import json
import os
import ssl
import sys
import urllib.error
import urllib.request
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n import _  # noqa: E402

__version__ = "0.1.0"

DEFAULT_SPACE_URL = "https://baidu-unlimited-svg.hf.space"
INPUT_RESOLUTION = 2048          # the model works on a 2048 x 2048 canvas
PAD_COLOR = (127, 127, 127)      # same padding colour as the Space (mean 0.5)
USER_AGENT = "unlimited-svg-inkscape/" + __version__


class SpaceError(Exception):
    """An error from the Space. `partial` keeps any SVG received before it."""

    def __init__(self, message, partial=""):
        super().__init__(message)
        self.partial = partial


# --------------------------------------------------------------------------
# Token and TLS
# --------------------------------------------------------------------------

def find_token(explicit=""):
    """Return (token, where_it_came_from). Empty token if none is found."""
    explicit = (explicit or "").strip()
    if explicit:
        return explicit, _("extension options")
    for var in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN"):
        value = os.environ.get(var, "").strip()
        if value:
            return value, _("environment variable {name}").format(name=var)
    hf_home = os.environ.get("HF_HOME") or os.path.expanduser("~/.cache/huggingface")
    path = os.environ.get("HF_TOKEN_PATH") or os.path.join(hf_home, "token")
    try:
        with open(path, encoding="utf-8") as fh:
            value = fh.read().strip()
        if value:
            return value, path
    except OSError:
        pass
    return "", None


def ssl_context():
    """Inkscape's bundled Python has no default CA store: point it at one."""
    candidates = []
    try:
        import certifi
        candidates.append(certifi.where())
    except ImportError:
        pass
    candidates.append("/etc/ssl/cert.pem")
    for cafile in candidates:
        if cafile and os.path.isfile(cafile):
            return ssl.create_default_context(cafile=cafile)
    return ssl.create_default_context()


# --------------------------------------------------------------------------
# Image preparation
# --------------------------------------------------------------------------

def prepare_image(data):
    """Turn image bytes into the 2048 x 2048 JPEG the model expects.

    Returns (jpeg_bytes, (width, height)) where the size is the source image's
    pixel size. The image is centred on a grey square, like the Space does, so
    the SVG's square canvas maps onto that padded square.
    """
    try:
        from PIL import Image, ImageOps
    except ImportError as exc:
        raise SpaceError(_("Pillow (PIL) is required to prepare the image.")) from exc
    try:
        img = Image.open(io.BytesIO(data))
        img.load()
    except Exception as exc:
        raise SpaceError(_("Could not read the image: {error}").format(error=exc)) from exc
    img = ImageOps.exif_transpose(img)
    size = img.size
    if img.mode in ("RGBA", "LA", "PA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        white = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        img = Image.alpha_composite(white, rgba)
    img = img.convert("RGB")
    square = ImageOps.pad(img, (INPUT_RESOLUTION, INPUT_RESOLUTION), color=PAD_COLOR)
    out = io.BytesIO()
    square.save(out, "JPEG", quality=95)
    return out.getvalue(), size


# --------------------------------------------------------------------------
# Space client
# --------------------------------------------------------------------------

def _friendly(message):
    """Add a hint to the Space's most common errors."""
    if "ZeroGPUQuotaExceeded" in message:
        return _("The Hugging Face GPU quota (ZeroGPU) has run out. Use your HF token, "
                 "wait until it renews, or lower 'Tokens per GPU call'.") + "\n\n" + message
    if "ZeroGPUIllegalDuration" in message:
        return _("The request asks for more GPU time than this account allows. Lower "
                 "'Tokens per GPU call' or use a token (PRO allows more).") + "\n\n" + message
    return message


class SpaceClient:
    def __init__(self, base_url=DEFAULT_SPACE_URL, token="", timeout=330):
        self.base_url = (base_url or DEFAULT_SPACE_URL).rstrip("/")
        self.token = token or ""
        self.timeout = timeout
        self.context = ssl_context()

    # -- low level ---------------------------------------------------------
    def _open(self, url, data=None, headers=None):
        hdrs = {"User-Agent": USER_AGENT}
        if self.token:
            hdrs["Authorization"] = "Bearer " + self.token
        hdrs.update(headers or {})
        req = urllib.request.Request(url, data=data, headers=hdrs)
        try:
            return urllib.request.urlopen(req, timeout=self.timeout, context=self.context)
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")[:500]
            if exc.code == 401:
                raise SpaceError(_("Hugging Face rejected the token (401). Check that it "
                                   "is correct and has not expired.")) from exc
            raise SpaceError(_("HTTP {code} at {url}: {body}").format(
                code=exc.code, url=url, body=body)) from exc
        except urllib.error.URLError as exc:
            raise SpaceError(_("Could not connect to {url}: {reason}").format(
                url=url, reason=exc.reason)) from exc

    def _json(self, url, data=None, headers=None):
        with self._open(url, data, headers) as resp:
            return json.load(resp)

    # -- account -----------------------------------------------------------
    def hf_account(self):
        """The account the token belongs to (None without a token)."""
        if not self.token:
            return None
        info = self._json("https://huggingface.co/api/whoami-v2")
        return info.get("name")

    def whoami(self):
        """What the Space sees: whether ZeroGPU will charge an account or the IP."""
        return self._json(self.base_url + "/api/whoami")

    # -- generation --------------------------------------------------------
    def upload(self, jpeg):
        boundary = "----unlimitedsvg" + uuid.uuid4().hex
        body = (
            "--%s\r\nContent-Disposition: form-data; name=\"files\"; "
            "filename=\"image.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n" % boundary
        ).encode() + jpeg + ("\r\n--%s--\r\n" % boundary).encode()
        paths = self._json(self.base_url + "/gradio_api/upload", body,
                           {"Content-Type": "multipart/form-data; boundary=" + boundary})
        if not paths:
            raise SpaceError(_("The Space did not return the path of the uploaded image."))
        return paths[0]

    def stream(self, image_path, temperature, max_tokens, partial_svg=""):
        """Yield the Space's payload dicts: {"add"...}, then {"done"...}."""
        payload = json.dumps({
            "image_path": image_path,
            "temperature": float(temperature),
            "max_tokens": int(max_tokens),
            "partial_svg": partial_svg,
        }).encode()
        event = self._json(self.base_url + "/gradio_api/call/v2/generate", payload,
                           {"Content-Type": "application/json"})
        event_id = event.get("event_id")
        if not event_id:
            raise SpaceError(_("Unexpected response from the Space: {response!r}").format(
                response=event))
        current = None
        with self._open(self.base_url + "/gradio_api/call/generate/" + event_id) as resp:
            for raw in resp:
                line = raw.decode("utf-8", "replace").rstrip("\r\n")
                if line.startswith("event:"):
                    current = line[6:].strip()
                    continue
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if current == "error":
                    raise SpaceError(_friendly(
                        _("The Space returned an error: {error}").format(error=data)))
                if current == "complete":
                    return          # repeats the last payload: already handled
                if current != "generating" or data in ("", "null"):
                    continue
                for item in json.loads(data):
                    obj = json.loads(item) if isinstance(item, str) else item
                    if isinstance(obj, dict) and obj.get("error"):
                        raise SpaceError(_friendly(str(obj["error"])))
                    yield obj

    def vectorize(self, image_bytes, temperature=0.0, max_tokens=8192,
                  tokens_per_call=2048, progress=None):
        """Return (svg_text, info). Long SVGs are finished over several calls."""
        jpeg, size = prepare_image(image_bytes)
        server_path = self.upload(jpeg)
        svg, produced, calls = "", 0, 0
        while produced < max_tokens:
            ask = max(1, min(tokens_per_call, max_tokens - produced))
            done = None
            try:
                for obj in self.stream(server_path, temperature, ask, svg):
                    if "add" in obj:
                        svg += obj["add"]
                    elif obj.get("done"):
                        done = obj
            except SpaceError as exc:
                exc.partial = svg
                raise
            calls += 1
            if done is None:
                break
            produced += int(done.get("tokens", 0))
            if progress:
                progress(calls, produced)
            hit_limit = int(done.get("tokens", 0)) >= int(done.get("limit", 0))
            if "</svg>" in svg or not hit_limit or not done.get("tokens"):
                break
        info = {"size": size, "tokens": produced, "calls": calls,
                "complete": "</svg>" in svg}
        return svg, info


# --------------------------------------------------------------------------
# Command line
# --------------------------------------------------------------------------

def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=_("Vectorize an image with Unlimited-SVG."))
    ap.add_argument("image", nargs="?")
    ap.add_argument("output", nargs="?", default="output.svg")
    ap.add_argument("--token", default="")
    ap.add_argument("--space-url", default=DEFAULT_SPACE_URL)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--tokens-per-call", type=int, default=2048)
    ap.add_argument("--whoami", action="store_true", help=_("only check the token"))
    args = ap.parse_args(argv)

    token, source = find_token(args.token)
    client = SpaceClient(args.space_url, token)
    if token:
        print(_("Token: from {source}").format(source=source))
    else:
        print(_("Token: none (anonymous per-IP quota)"))
    if args.whoami or not args.image:
        print(_("Hugging Face account: {account}").format(account=client.hf_account()))
        print(_("The Space sees: {info}").format(info=client.whoami()))
        return 0
    with open(args.image, "rb") as fh:
        data = fh.read()
    try:
        svg, info = client.vectorize(
            data, args.temperature, args.max_tokens, args.tokens_per_call,
            progress=lambda c, t: print(_("  call {calls}: {tokens} tokens").format(
                calls=c, tokens=t)))
    except SpaceError as exc:
        print(_("Error: {error}").format(error=exc), file=sys.stderr)
        if exc.partial:
            with open(args.output, "w", encoding="utf-8") as fh:
                fh.write(exc.partial)
            print(_("Partial SVG saved to {path}").format(path=args.output), file=sys.stderr)
        return 1
    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(_("Saved {path} ({info})").format(path=args.output, info=info))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
