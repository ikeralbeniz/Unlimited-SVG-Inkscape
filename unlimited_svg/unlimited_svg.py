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

import inkex  # noqa: E402
from inkex import ClipPath, Group, Image, Rectangle, Transform  # noqa: E402
from lxml import etree  # noqa: E402

import hf_client  # noqa: E402
from i18n import _  # noqa: E402

# Attributes of the result's <svg> root that are not carried over to the group.
ROOT_SKIP = {"width", "height", "viewBox", "version", "x", "y", "id",
             "preserveAspectRatio", "baseProfile"}
URL_REF = re.compile(r"url\(\s*([\"']?)#([^)\"'\s]+)\1\s*\)")
CSS_ID = re.compile(r"(?<![\w-])#([A-Za-z_][\w-]*)")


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
        pars.add_argument("--space_url", default=hf_client.DEFAULT_SPACE_URL)
        pars.add_argument("--image_file", default="")
        pars.add_argument("--temperature", type=float, default=0.0)
        pars.add_argument("--max_tokens", type=int, default=8192)
        pars.add_argument("--tokens_per_call", type=int, default=2048)
        pars.add_argument("--clip", type=inkex.Boolean, default=True)
        pars.add_argument("--hide_original", type=inkex.Boolean, default=False)

    # ------------------------------------------------------------------
    def effect(self):
        token, source = hf_client.find_token(self.options.hf_token)
        self.token_source = source
        self.client = hf_client.SpaceClient(self.options.space_url, token)

        if self.options.tab.strip('"') == "account":
            self.check_account()
            return False        # nothing changed in the drawing

        images = list(self.svg.selection.filter(Image).values())
        if not images and not self.options.image_file.strip():
            raise inkex.AbortExtension(
                _("Select one or more images on the canvas, or choose a file in the "
                  "'File' field."))

        if not token:
            self.msg(_("Warning: without a Hugging Face token the anonymous per-IP "
                       "quota is used, and it runs out quickly."))

        if images:
            for img in images:
                data, label = self.read_image(img)
                self.vectorize_into(data, label, img)
        else:
            path = os.path.expanduser(self.options.image_file.strip())
            try:
                with open(path, "rb") as fh:
                    data = fh.read()
            except OSError as exc:
                raise inkex.AbortExtension(
                    _("Could not open {path}: {error}").format(path=path, error=exc))
            self.vectorize_into(data, os.path.basename(path), None)

    # ------------------------------------------------------------------
    def check_account(self):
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
            header, _, payload = href.partition(",")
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
    def vectorize_into(self, data, label, img):
        opts = self.options
        try:
            svg_text, info = self.client.vectorize(
                data, opts.temperature, opts.max_tokens, opts.tokens_per_call)
        except hf_client.SpaceError as exc:
            if not exc.partial:
                raise inkex.AbortExtension(str(exc))
            self.msg(_("Error on '{label}', inserting the partial SVG received:\n"
                       "{error}").format(label=label, error=exc))
            svg_text, info = exc.partial, None
            pixel_size = self.pixel_size(data)
        else:
            pixel_size = info["size"]

        root = self.parse_result(svg_text, label)
        outer = self.build_group(root, label, pixel_size, img)

        if info is not None:
            msg = _("'{label}': {tokens} tokens in {calls} call(s).").format(
                label=label, tokens=info["tokens"], calls=info["calls"])
            if not info["complete"]:
                msg += " " + _("The SVG is incomplete (token limit reached): raise "
                               "'Maximum total tokens'.")
            self.msg(msg)
        return outer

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
        text = svg_text[start:]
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
        layer = img.getparent() if img is not None else self.svg.get_current_layer()

        # Rectangle the bitmap content occupies, in the image's user space.
        if img is not None:
            x, y = _num(img.get("x")), _num(img.get("y"))
            w, h = _num(img.get("width"), pw), _num(img.get("height"), ph)
            par = (img.get("preserveAspectRatio") or "xMidYMid meet").strip()
            if par.startswith("none"):
                cw, ch, ox, oy = w, h, x, y
            else:
                s = min(w / pw, h / ph)
                cw, ch = pw * s, ph * s
                ax = 0.0 if "xMin" in par else (1.0 if "xMax" in par else 0.5)
                ay = 0.0 if "YMin" in par else (1.0 if "YMax" in par else 0.5)
                ox, oy = x + (w - cw) * ax, y + (h - ch) * ay
            outer_transform = img.transform
        else:
            cw, ch = self.svg.unittouu("%gpx" % pw), self.svg.unittouu("%gpx" % ph)
            ox = oy = 0.0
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
            rect = Rectangle(x=str(ox), y=str(oy), width=str(cw), height=str(ch))
            clip.append(rect)
            self.svg.defs.append(clip)
            outer.set("clip-path", "url(#%s)" % clip.get_id())

        if img is not None:
            layer.insert(layer.index(img) + 1, outer)
            if self.options.hide_original:
                img.style["display"] = "none"
        else:
            layer.append(outer)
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
