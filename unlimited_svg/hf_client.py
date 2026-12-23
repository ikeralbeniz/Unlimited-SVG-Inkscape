#!/usr/bin/env python3
"""Client for the Unlimited-SVG Hugging Face Space (Gradio API).

Standard library only, plus Pillow for preparing the image (Inkscape ships it).
Also usable from the terminal:

    python3 hf_client.py image.png output.svg [--temperature 0.2] [--whoami]
"""
import base64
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

__version__ = "0.2.0"

DEFAULT_SPACE_URL = "https://baidu-unlimited-svg.hf.space"
INPUT_RESOLUTION = 2048          # the model works on a 2048 x 2048 canvas
PROMPT = "<image> SVG:"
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

def prepare_image(data, fmt="JPEG"):
    """Turn image bytes into the 2048 x 2048 image the model expects.

    Returns (image_bytes, (width, height)) where the size is the source image's
    pixel size. The image is centred on a grey square, like Baidu's own clients
    do, so the SVG's square canvas maps onto that padded square.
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
    square = ImageOps.pad(img, (INPUT_RESOLUTION, INPUT_RESOLUTION),
                          method=Image.BICUBIC, color=PAD_COLOR)
    out = io.BytesIO()
    if fmt == "PNG":
        square.save(out, "PNG")
    else:
        square.save(out, "JPEG", quality=95)
    return out.getvalue(), size


# --------------------------------------------------------------------------
# Backends
# --------------------------------------------------------------------------

BACKEND_SPACE = "hf_space"
BACKEND_OPENAI = "openai"
MIN_USEFUL_LIMIT = 16     # a call allowed fewer tokens than this means the context is full

# Repetition loops. At low temperature the model can get stuck writing the same
# text forever (for example the same coordinates inside one path), until it runs
# out of tokens. Text that repeats exactly over this many characters is a loop.
LOOP_MIN_CHARS = 2000
LOOP_MAX_PERIOD = 800     # longest repeating unit that is looked for
LOOP_MIN_REPEATS = 3
LOOP_CHECK_EVERY = 500    # characters received between checks


def find_loop(text):
    """Where a repetition loop at the end of `text` should be cut, or -1.

    The cut keeps one copy of the repeated unit, so that a repeated element
    is still drawn once.
    """
    n = len(text)
    for period in range(1, LOOP_MAX_PERIOD + 1):
        span = max(LOOP_MIN_CHARS, period * LOOP_MIN_REPEATS)
        if span + period > n:
            break
        if text[n - span:] == text[n - span - period:n - period]:
            start = n - span - period
            while start > 0 and text[start - 1] == text[start - 1 + period]:
                start -= 1
            return start + period
    return -1


class LoopWatch:
    """Checks the growing SVG for a repetition loop every few hundred characters."""

    def __init__(self):
        self.checked = 0

    def cut(self, svg):
        if len(svg) - self.checked < LOOP_CHECK_EVERY:
            return -1
        self.checked = len(svg)
        return find_loop(svg)


def close_partial_svg(text):
    """Finish the tag a truncated SVG ends in, so that it is not thrown away.

    A parser in recovery mode closes open elements, but drops a start tag that
    was cut off, such as <path d="M10 10 L20 (the one that was being drawn).
    """
    lt, gt = text.rfind("<"), text.rfind(">")
    if lt <= gt:
        return text
    tag = text[lt:]
    if tag.startswith("</") or tag.startswith("<!") or tag.startswith("<?"):
        return text[:lt]
    if tag.count('"') % 2:
        value_start = tag.rfind('"') + 1
        value = tag[value_start:]
        if tag[:value_start].rstrip('"').rstrip().endswith("d="):
            # Path data: drop the command that was being written.
            last = max(value.rfind(c) for c in "MmLlHhVvCcSsQqTtAaZz")
            value = value[:last] if last > 0 else ""
        tag = tag[:value_start] + value.rstrip() + '"'
    else:
        parts = tag.rstrip().rstrip("/").rsplit(None, 1)
        if len(parts) == 2 and '"' not in parts[1] and (
                "=" not in parts[1] or parts[1].endswith("=")):
            parts = parts[:1]       # an attribute cut before its value
        tag = " ".join(parts)
    return text[:lt] + tag + "/>"


def _friendly(message):
    """Add a hint to the Space's most common errors."""
    if "ZeroGPUQuotaExceeded" in message:
        return _("The Hugging Face GPU quota (ZeroGPU) has run out. Use your HF token, "
                 "wait until it renews, or lower 'Tokens per GPU call'.") + "\n\n" + message
    if "ZeroGPUIllegalDuration" in message:
        return _("The request asks for more GPU time than this account allows. Lower "
                 "'Tokens per GPU call' or use a token (PRO allows more).") + "\n\n" + message
    return message


class _HTTPClient:
    """Shared HTTP plumbing: TLS, bearer auth and error messages."""

    rejected_401 = ""

    def __init__(self, base_url, token="", timeout=330):
        self.base_url = base_url.rstrip("/")
        self.token = token or ""
        self.timeout = timeout
        self.context = ssl_context()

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
                raise SpaceError(self.rejected_401) from exc
            raise SpaceError(_("HTTP {code} at {url}: {body}").format(
                code=exc.code, url=url, body=body)) from exc
        except urllib.error.URLError as exc:
            raise SpaceError(_("Could not connect to {url}: {reason}").format(
                url=url, reason=exc.reason)) from exc

    def _json(self, url, data=None, headers=None):
        with self._open(url, data, headers) as resp:
            return json.load(resp)

    @staticmethod
    def _info(size, produced, calls, svg, context_full=False, loop=False):
        return {"size": size, "tokens": produced, "calls": calls,
                "complete": "</svg>" in svg, "context_full": context_full, "loop": loop}


class SpaceClient(_HTTPClient):
    """Baidu's Hugging Face Space (or a duplicate), through its Gradio API."""

    def __init__(self, base_url=DEFAULT_SPACE_URL, token="", timeout=330):
        super().__init__(base_url or DEFAULT_SPACE_URL, token, timeout)
        self.rejected_401 = _("Hugging Face rejected the token (401). Check that it "
                              "is correct and has not expired.")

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
                  tokens_per_call=2048, progress=None, start_svg="", on_text=None):
        """Return (svg_text, info). Long SVGs are finished over several calls.

        With start_svg, generation resumes from that partial SVG. max_tokens
        counts only the new tokens of this run. on_text(svg_so_far) is called
        as text arrives.
        """
        jpeg, size = prepare_image(image_bytes)
        server_path = self.upload(jpeg)
        # The Space's "tokens" counts streamed text chunks (several tokens each), so
        # it cannot tell whether a call used its whole budget. Keep going until the
        # SVG is closed, the budget is spent, or a call adds nothing.
        svg, spent, calls, context_full, loop = start_svg or "", 0, 0, False, False
        watch = LoopWatch()
        while spent < max_tokens and "</svg>" not in svg:
            ask = max(1, min(tokens_per_call, max_tokens - spent))
            before, done = len(svg), None
            stream = self.stream(server_path, temperature, ask, svg)
            try:
                for obj in stream:
                    if "add" in obj:
                        svg += obj["add"]
                        cut = watch.cut(svg)
                        if cut >= 0:
                            svg, loop = svg[:cut], True
                            break
                        if on_text:
                            on_text(svg)
                    elif obj.get("done"):
                        done = obj
            except SpaceError as exc:
                exc.partial = svg
                raise
            finally:
                stream.close()
            calls += 1
            if loop:
                spent += ask
                break
            if done is None:
                break
            limit = int(done.get("limit") or ask)
            spent += min(ask, limit)
            if progress:
                progress(calls, spent)
            if limit < min(ask, MIN_USEFUL_LIMIT):
                context_full = True     # the server had no room left for more tokens
                break
            if len(svg) == before:
                break                   # no progress: do not loop
        return svg, self._info(size, spent, calls, svg, context_full, loop)


class OpenAIClient(_HTTPClient):
    """An OpenAI-compatible server, such as Baidu's documented `vllm serve`."""

    MAX_TOKENS = 30000      # Baidu's client asks for at most this many tokens
    # Seconds without receiving anything before giving up. A server busy with
    # another request (llama-server --parallel 1) or one that dropped a queued
    # request would otherwise leave Inkscape waiting forever.
    IDLE_TIMEOUT = 300

    def __init__(self, base_url, api_key="", model="Unlimited-SVG", timeout=IDLE_TIMEOUT):
        super().__init__(base_url, api_key, timeout)
        self.model = model or "Unlimited-SVG"
        self.rejected_401 = _("The server rejected the API key (401).")

    def models(self):
        """Model names the server offers (used to check the connection)."""
        data = self._json(self.base_url + "/models")
        return [m.get("id") for m in data.get("data", [])]

    def vectorize(self, image_bytes, temperature=0.0, max_tokens=8192,
                  tokens_per_call=0, progress=None, start_svg="", on_text=None):
        """Return (svg_text, info) from one streamed chat completion."""
        png, size = prepare_image(image_bytes, fmt="PNG")
        url = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
        messages = [{"role": "user", "content": [
            {"type": "image_url", "image_url": {"url": url}},
            {"type": "text", "text": PROMPT},
        ]}]
        body = {
            "model": self.model, "messages": messages, "stream": True,
            "temperature": float(temperature), "top_p": 1, "top_k": 0,
            "repetition_penalty": 1,
            "max_tokens": int(max(1, min(max_tokens, self.MAX_TOKENS))),
            "stream_options": {"include_usage": True},
        }
        if start_svg:
            # vLLM: resume the open assistant message instead of starting a new one.
            messages.append({"role": "assistant", "content": start_svg})
            body.update(continue_final_message=True, add_generation_prompt=False)
        svg, produced, finish, exact, loop = start_svg or "", 0, None, None, False
        watch = LoopWatch()
        try:
            with self._open(self.base_url + "/chat/completions", json.dumps(body).encode(),
                            {"Content-Type": "application/json",
                             "Accept": "text/event-stream"}) as resp:
                for raw in resp:
                    line = raw.decode("utf-8", "replace").strip()
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    chunk = json.loads(data)
                    if chunk.get("error"):
                        raise SpaceError(_("The server returned an error: {error}").format(
                            error=chunk["error"]))
                    usage = chunk.get("usage") or {}
                    if usage.get("completion_tokens"):
                        exact = int(usage["completion_tokens"])
                    for choice in chunk.get("choices") or []:
                        text = (choice.get("delta") or {}).get("content") or ""
                        if text:
                            svg += text
                            produced += 1
                            cut = watch.cut(svg)
                            if cut >= 0:
                                svg, loop = svg[:cut], True
                                break
                            if on_text:
                                on_text(svg)
                        finish = choice.get("finish_reason") or finish
                    if loop:
                        break       # closing the connection stops the server
        except SpaceError as exc:
            exc.partial = svg
            raise
        except TimeoutError as exc:
            raise SpaceError(_("The server sent nothing for {seconds} seconds. It may be busy "
                               "with another request, or it dropped this one. What was received "
                               "so far has been kept.").format(seconds=self.timeout),
                             partial=svg) from exc
        except (OSError, ValueError) as exc:
            raise SpaceError(_("The connection to the server was interrupted: {error}")
                             .format(error=exc), partial=svg) from exc
        produced = exact if exact is not None else produced
        if progress:
            progress(1, produced)
        return svg, self._info(size, produced, 1, svg, loop=loop)


def make_client(backend, url, token="", api_key="", model=""):
    """Build the client for the configured backend."""
    if backend == BACKEND_OPENAI:
        if not url or "hf.space" in url:
            raise SpaceError(_("Set 'Server URL' to your OpenAI-compatible server, for "
                               "example http://127.0.0.1:10000/v1"))
        return OpenAIClient(url, api_key, model)
    return SpaceClient(url or DEFAULT_SPACE_URL, token)


# --------------------------------------------------------------------------
# Command line
# --------------------------------------------------------------------------

def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=_("Vectorize an image with Unlimited-SVG."))
    ap.add_argument("image", nargs="?")
    ap.add_argument("output", nargs="?", default="output.svg")
    ap.add_argument("--backend", choices=(BACKEND_SPACE, BACKEND_OPENAI), default=BACKEND_SPACE)
    ap.add_argument("--url", "--space-url", dest="url", default="",
                    help=_("server URL (default: Baidu's Space)"))
    ap.add_argument("--token", default="", help=_("Hugging Face token"))
    ap.add_argument("--api-key", default="", help=_("API key of the OpenAI-compatible server"))
    ap.add_argument("--model", default="Unlimited-SVG",
                    help=_("model name on the OpenAI-compatible server"))
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--tokens-per-call", type=int, default=2048)
    ap.add_argument("--resume", metavar="PARTIAL_SVG",
                    help=_("continue from a partial SVG saved by an earlier run"))
    ap.add_argument("--whoami", action="store_true", help=_("only check the connection"))
    args = ap.parse_args(argv)

    token, source = find_token(args.token)
    try:
        client = make_client(args.backend, args.url, token, args.api_key, args.model)
        if args.whoami or not args.image:
            if isinstance(client, OpenAIClient):
                print(_("Models on the server: {models}").format(
                    models=", ".join(client.models())))
                return 0
            if token:
                print(_("Token: from {source}").format(source=source))
            else:
                print(_("Token: none (anonymous per-IP quota)"))
            print(_("Hugging Face account: {account}").format(account=client.hf_account()))
            print(_("The Space sees: {info}").format(info=client.whoami()))
            return 0
        with open(args.image, "rb") as fh:
            data = fh.read()
        start = ""
        if args.resume:
            with open(args.resume, encoding="utf-8") as fh:
                start = fh.read()
        svg, info = client.vectorize(
            data, args.temperature, args.max_tokens, args.tokens_per_call,
            progress=lambda c, t: print(_("  call {calls}: {tokens} tokens").format(
                calls=c, tokens=t)), start_svg=start)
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
    if not info["complete"]:
        print(_("The SVG is incomplete. Continue it with: --resume {path}").format(
            path=args.output))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
