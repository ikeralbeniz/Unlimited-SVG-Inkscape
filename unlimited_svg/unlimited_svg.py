#!/usr/bin/env python3
"""Inkscape extension: redraw bitmap images as editable SVG with Unlimited-SVG.

The model runs in the cloud, in Baidu's Hugging Face Space, through its
Gradio API. A Hugging Face token makes the GPU time count against the user's
account instead of the anonymous per-IP quota.
"""
import base64
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Tell i18n to follow Inkscape's interface language (see i18n.py).
os.environ["UNLIMITED_SVG_UNDER_INKSCAPE"] = "1"

import inkex  # noqa: E402
from inkex import ClipPath, Group, Image, Metadata, Rectangle, Transform  # noqa: E402
from lxml import etree  # noqa: E402

import hf_client  # noqa: E402
import preview  # noqa: E402
from i18n import _  # noqa: E402

# Attributes of the result's <svg> root that are not carried over to the group.
ROOT_SKIP = {"width", "height", "viewBox", "version", "x", "y", "id",
             "preserveAspectRatio", "baseProfile"}
URL_REF = re.compile(r"url\(\s*([\"']?)#([^)\"'\s]+)\1\s*\)")
CSS_ID = re.compile(r"(?<![\w-])#([A-Za-z_][\w-]*)")
# Where an incomplete result keeps what it needs to be continued later.
STATE_NS = "https://github.com/ikeralbeniz/Unlimited-SVG-Inkscape"
STATE_TAG = "{%s}state" % STATE_NS


def _num(value, default=0.0):
    """Parse an SVG length, converting units to px where present."""
    if value is None or str(value).strip() == "":
        return default
    value = str(value).strip()
    if re.search(r"[a-z]", value, re.I):
        try:
            return inkex.units.convert_unit(value, "px")
        except Exception:
            pass
    match = re.match(r"[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?", value)
    return float(match.group(0)) if match else default


class UnlimitedSVG(inkex.EffectExtension):
    def add_arguments(self, pars):
        pars.add_argument("--tab", default="vectorize")
        pars.add_argument("--hf_token", default="")
        pars.add_argument("--backend", default=hf_client.BACKEND_SPACE)
        pars.add_argument("--space_url", default=hf_client.DEFAULT_SPACE_URL)
        pars.add_argument("--api_key", default="")
        pars.add_argument("--model", default="Unlimited-SVG")
        pars.add_argument("--image_file", default="")
        pars.add_argument("--temperature", type=float, default=0.0)
        pars.add_argument("--max_tokens", type=int, default=8192)
        pars.add_argument("--tokens_per_call", type=int, default=2048)
        pars.add_argument("--clip", type=inkex.Boolean, default=True)
        pars.add_argument("--hide_original", type=inkex.Boolean, default=False)
        pars.add_argument("--live_preview", type=inkex.Boolean, default=False)

    # ------------------------------------------------------------------
    def effect(self):
        opts = self.options
        token, source = hf_client.find_token(opts.hf_token)
        self.token_source = source
        self.backend = opts.backend.strip('"') or hf_client.BACKEND_SPACE
        try:
            self.client = hf_client.make_client(
                self.backend, opts.space_url.strip(), token, opts.api_key.strip(),
                opts.model.strip())
        except hf_client.SpaceError as exc:
            raise inkex.AbortExtension(str(exc))

        if opts.tab.strip('"') == "account":
            self.check_account()
            return False        # nothing changed in the drawing

        selected = list(self.svg.selection.values())
        to_continue = [el for el in selected if self.read_state(el) is not None]
        continued_sources = {self.read_state(el).get("source") for el in to_continue}
        images = [el for el in selected
                  if isinstance(el, Image) and el.get_id() not in continued_sources]
        if not images and not to_continue and not opts.image_file.strip():
            raise inkex.AbortExtension(
                _("Select one or more images on the canvas, or choose a file in the "
                  "'File' field."))

        if self.backend == hf_client.BACKEND_SPACE and not token:
            self.msg(_("Warning: without a Hugging Face token the anonymous per-IP "
                       "quota is used, and it runs out quickly."))

        for group in to_continue:
            self.continue_result(group)
        for img in images:
            data, label = self.read_image(img)
            self.vectorize_into(data, label, img)
        if not images and not to_continue:
            path = os.path.expanduser(opts.image_file.strip())
            self.vectorize_into(self.read_file(path), os.path.basename(path), None,
                                source_file=path)

    @staticmethod
    def read_file(path):
        try:
            with open(path, "rb") as fh:
                return fh.read()
        except OSError as exc:
            raise inkex.AbortExtension(
                _("Could not open {path}: {error}").format(path=path, error=exc))

    # ------------------------------------------------------------------
    def check_account(self):
        if isinstance(self.client, hf_client.OpenAIClient):
            try:
                models = self.client.models()
            except hf_client.SpaceError as exc:
                raise inkex.AbortExtension(str(exc))
            lines = [_("Connected to {url}").format(url=self.client.base_url),
                     _("Models on the server: {models}").format(models=", ".join(models))]
            if self.client.model not in models:
                lines.append(_("Warning: the server does not offer the model '{model}'. "
                               "Check 'Model name'.").format(model=self.client.model))
            self.msg("\n".join(lines))
            return
        try:
            account = self.client.hf_account()
            seen = self.client.whoami()
        except hf_client.SpaceError as exc:
            raise inkex.AbortExtension(str(exc))
        lines = []
        if self.client.token:
            lines.append(_("Token read from: {source}").format(source=self.token_source))
            lines.append(_("Hugging Face account: {account}").format(account=account))
        else:
            lines.append(_("No token: the anonymous per-IP quota will be used."))
        lines.append(_("The Space identifies the request as: {user}").format(
            user=seen.get("user") or _("anonymous (per-IP quota)")))
        if seen.get("error"):
            lines.append(_("Hugging Face proxy warning: {warning}").format(
                warning=seen["error"]))
        self.msg("\n".join(lines))

    # ------------------------------------------------------------------
    def read_image(self, img):
        """Return (bytes, label) for an <image>, embedded or linked."""
        href = img.get("xlink:href") or img.get("href") or ""
        label = img.label or img.get_id()
        if href.startswith("data:"):
            header, _sep, payload = href.partition(",")
            if "svg" in header:
                raise inkex.AbortExtension(
                    _("'{label}' is already an embedded SVG.").format(label=label))
            if ";base64" in header:
                return base64.b64decode(re.sub(r"\s+", "", payload)), label
            return urllib.parse.unquote_to_bytes(payload), label

        candidates = []
        if href:
            if href.startswith("file:"):
                candidates.append(urllib.parse.unquote(urllib.parse.urlparse(href).path))
            else:
                candidates.append(self.absolute_href(urllib.parse.unquote(href)))
        absref = img.get("sodipodi:absref")
        if absref:
            candidates.append(absref)
        for path in candidates:
            if os.path.isfile(path):
                with open(path, "rb") as fh:
                    return fh.read(), os.path.basename(path)
        raise inkex.AbortExtension(
            _("Cannot find the image file for '{label}' ({href}). Save the document "
              "or embed the image.").format(label=label, href=href or _("no link")))

    # ------------------------------------------------------------------
    def vectorize_into(self, data, label, img, source_file="", start_svg="",
                       replace=None):
        """Vectorize one image and insert the result (or replace `replace`)."""
        opts = self.options
        info, error = None, None
        live = preview.LivePreview(label, data, start_svg) if opts.live_preview else None
        try:
            svg_text, info = self.client.vectorize(
                data, opts.temperature, opts.max_tokens, opts.tokens_per_call,
                start_svg=start_svg, on_text=live.update if live else None)
        except hf_client.SpaceError as exc:
            if not exc.partial or exc.partial == start_svg:
                if live:
                    live.finish("error", message=str(exc))
                raise inkex.AbortExtension(str(exc))
            error = exc
            svg_text = exc.partial
            pixel_size = self.pixel_size(data)
        else:
            pixel_size = info["size"]
        if live:
            state = "complete" if "</svg>" in svg_text else (
                "error" if error is not None else "incomplete")
            message = str(error) if error is not None else ""
            if info is not None and info.get("loop"):
                message = _("The model got stuck repeating the same thing. Try a higher "
                            "temperature.")
            live.finish(state, svg_text, message)

        root = self.parse_result(svg_text, label)
        outer = self.build_group(root, label, pixel_size, img)
        complete = "</svg>" in svg_text
        if not complete:
            self.save_state(outer, svg_text, img, source_file, label)

        if replace is not None:
            parent = replace.getparent()
            parent.insert(parent.index(replace), outer)
            old_clip = URL_REF.search(replace.get("clip-path") or "")
            if old_clip is not None:
                clip = self.svg.getElementById(old_clip.group(2))
                if clip is not None:
                    clip.getparent().remove(clip)
            parent.remove(replace)
        elif img is not None:
            layer = img.getparent()
            layer.insert(layer.index(img) + 1, outer)
        else:
            self.svg.get_current_layer().append(outer)
        if img is not None and opts.hide_original:
            img.style["display"] = "none"

        self.report(label, outer, info, complete, error)
        return outer

    def report(self, label, outer, info, complete, error):
        """One message per image that starts with its real state.

        Inkscape's own progress text ("... completed, loading result") only means
        the script finished, so the first line must say whether the SVG is done.
        """
        stats = ""
        if info is not None:
            stats = _("{tokens} tokens in {calls} call(s)").format(
                tokens=info["tokens"], calls=info["calls"])
        if complete:
            self.msg(_("✔ '{label}': SVG complete ({stats}).").format(label=label, stats=stats))
            return
        if info is not None and info.get("loop"):
            self.msg(_("⚠ '{label}': SVG INCOMPLETE. The model got stuck repeating the same "
                       "thing, so it was stopped and the repetition removed. Raise "
                       "'Temperature' (for example to 0.3) and click Apply again: with the "
                       "group '{group}' selected to continue it, or with the image selected "
                       "to start over.").format(label=label, group=outer.label))
            return
        if info is not None and info.get("context_full"):
            self.msg(_("⚠ '{label}': SVG INCOMPLETE, and it cannot be continued: the model "
                       "has used up its whole context (about 32,000 tokens). Crop, split or "
                       "simplify the image.").format(label=label))
            return
        if error is not None:
            lines = [_("⚠ '{label}': SVG INCOMPLETE. The generation stopped with an error; "
                       "what was received so far has been inserted.").format(label=label),
                     str(error)]
        else:
            lines = [_("⚠ '{label}': SVG INCOMPLETE ({stats}): it reached 'Maximum total "
                       "tokens'.").format(label=label, stats=stats)]
        lines.append(_("To continue it, select the group '{group}' and click Apply again. "
                       "You can raise 'Maximum total tokens' for each run.").format(
                           group=outer.label))
        self.msg("\n".join(lines))

    # ------------------------------------------------------------------
    def save_state(self, outer, svg_text, img, source_file, label):
        """Keep the raw partial SVG inside the group, so it can be continued."""
        meta = Metadata()
        meta.set("id", outer.get_id() + "-state")
        state = etree.SubElement(meta, STATE_TAG, nsmap={"usvg": STATE_NS})
        if img is not None:
            state.set("source", img.get_id())
        if source_file:
            state.set("source-file", source_file)
        state.set("label", label)
        state.text = svg_text
        outer.insert(0, meta)
        outer.label = outer.label + " " + _("(incomplete)")

    @staticmethod
    def read_state(el):
        """The saved state of an incomplete result group, or None."""
        if not isinstance(el, Group):
            return None
        for meta in el.iterchildren():
            if isinstance(meta.tag, str) and meta.tag.endswith("}metadata"):
                state = meta.find(STATE_TAG)
                if state is not None and state.text:
                    return state
        return None

    def continue_result(self, group):
        state = self.read_state(group)
        label = state.get("label") or group.label or group.get_id()
        source_id, source_file = state.get("source"), state.get("source-file")
        img = self.svg.getElementById(source_id) if source_id else None
        if img is not None:
            data, _label = self.read_image(img)
        elif source_file and os.path.isfile(source_file):
            data = self.read_file(source_file)
        else:
            raise inkex.AbortExtension(
                _("Cannot continue '{label}': its source image is no longer in the "
                  "document.").format(label=label))
        self.vectorize_into(data, label, img, source_file or "", start_svg=state.text,
                            replace=group)

    @staticmethod
    def pixel_size(data):
        from PIL import Image as PILImage, ImageOps
        import io
        with PILImage.open(io.BytesIO(data)) as im:
            return ImageOps.exif_transpose(im).size

    # ------------------------------------------------------------------
    @staticmethod
    def parse_result(svg_text, label):
        """Parse the model's SVG, repairing a truncated tail if needed."""
        start = svg_text.find("<svg")
        if start < 0:
            raise inkex.AbortExtension(
                _("The model did not return an SVG for '{label}'. It starts like "
                  "this:\n{start}").format(label=label, start=svg_text[:300]))
        text = hf_client.close_partial_svg(svg_text[start:])
        parser = etree.XMLParser(recover=True, huge_tree=True)
        root = etree.fromstring(text.encode("utf-8"), parser)
        if root is None:
            raise inkex.AbortExtension(
                _("Could not parse the SVG for '{label}'.").format(label=label))
        if not root.tag.startswith("{"):
            # No xmlns: put everything in the SVG namespace.
            for el in root.iter():
                if isinstance(el.tag, str) and not el.tag.startswith("{"):
                    el.tag = "{http://www.w3.org/2000/svg}" + el.tag
        clean = etree.tostring(root)
        return inkex.load_svg(clean).getroot()

    # ------------------------------------------------------------------
    def build_group(self, root, label, pixel_size, img):
        pw, ph = pixel_size

        # Rectangle the bitmap content occupies, in the image's user space.
        if img is not None:
            x, y = _num(img.get("x")), _num(img.get("y"))
            w, h = _num(img.get("width"), pw), _num(img.get("height"), ph)
            par = (img.get("preserveAspectRatio") or "xMidYMid meet").strip()
            if par.startswith("none"):
                cw, ch, ox, oy = w, h, x, y
            else:
                fit = max if "slice" in par else min
                s = fit(w / pw, h / ph)
                cw, ch = pw * s, ph * s
                ax = 0.0 if "xMin" in par else (1.0 if "xMax" in par else 0.5)
                ay = 0.0 if "YMin" in par else (1.0 if "YMax" in par else 0.5)
                ox, oy = x + (w - cw) * ax, y + (h - ch) * ay
            # Visible part: the content, cut to the image's box ("slice" overflows it).
            clip_box = (max(ox, x), max(oy, y), min(ox + cw, x + w), min(oy + ch, y + h))
            outer_transform = img.transform
        else:
            cw, ch = self.svg.unittouu("%gpx" % pw), self.svg.unittouu("%gpx" % ph)
            ox = oy = 0.0
            clip_box = (0.0, 0.0, cw, ch)
            outer_transform = Transform()

        # The model's square canvas covers the padded square around the content.
        sx, sy = cw / pw, ch / ph
        side = max(pw, ph)
        sq_x, sq_y = ox - (side - pw) / 2 * sx, oy - (side - ph) / 2 * sy
        sq_w, sq_h = side * sx, side * sy

        vb = (root.get("viewBox") or "").replace(",", " ").split()
        if len(vb) == 4:
            vx, vy, vw, vh = (float(v) for v in vb)
        else:
            vx = vy = 0.0
            vw = _num(root.get("width"), 1024.0)
            vh = _num(root.get("height"), vw)
        scale = min(sq_w / vw, sq_h / vh)
        tx = sq_x + (sq_w - vw * scale) / 2 - vx * scale
        ty = sq_y + (sq_h - vh * scale) / 2 - vy * scale

        outer = Group()
        outer.set("id", self.svg.get_unique_id("unlimited-svg"))
        outer.label = "Unlimited-SVG: %s" % label
        if not outer_transform == Transform():
            outer.transform = outer_transform

        inner = Group()
        inner.set("id", outer.get_id() + "-content")
        inner.transform = Transform(translate=(tx, ty)) @ Transform(scale=scale)
        for key, value in root.attrib.items():
            if not key.startswith("{") and key not in ROOT_SKIP:
                inner.set(key, value)
        for child in list(root):
            inner.append(child)
        self.prefix_ids(inner, outer.get_id() + "-")
        outer.append(inner)

        if self.options.clip:
            clip = ClipPath()
            clip.set("id", outer.get_id() + "-clip")
            x0, y0, x1, y1 = clip_box
            rect = Rectangle(x=str(x0), y=str(y0), width=str(max(0.0, x1 - x0)),
                             height=str(max(0.0, y1 - y0)))
            clip.append(rect)
            self.svg.defs.append(clip)
            outer.set("clip-path", "url(#%s)" % clip.get_id())
        return outer

    @staticmethod
    def prefix_ids(group, prefix):
        """Make the result's ids unique, so several results never collide."""
        mapping = {}
        for el in group.iter():
            old = el.get("id") if isinstance(el.tag, str) else None
            if old and el is not group:
                mapping[old] = prefix + old
                el.set("id", prefix + old)
        if not mapping:
            return

        def fix(value):
            return URL_REF.sub(
                lambda m: "url(%s#%s%s)" % (m.group(1), mapping.get(m.group(2), m.group(2)),
                                            m.group(1)), value)

        for el in group.iter():
            if not isinstance(el.tag, str):
                continue
            for key, value in list(el.attrib.items()):
                if key.endswith("href") and value.startswith("#") and value[1:] in mapping:
                    el.set(key, "#" + mapping[value[1:]])
                elif "url(" in value:
                    el.set(key, fix(value))
            if el.tag.endswith("}style") and el.text:
                el.text = CSS_ID.sub(
                    lambda m: "#" + mapping.get(m.group(1), m.group(1)), fix(el.text))


if __name__ == "__main__":
    UnlimitedSVG().run()
