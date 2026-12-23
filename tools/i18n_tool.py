#!/usr/bin/env python3
"""Translation tooling without GNU gettext.

    python3 tools/i18n_tool.py pot       # po/unlimited_svg.pot from .inx and _() calls
    python3 tools/i18n_tool.py compile   # po/<lang>.po -> unlimited_svg/locale/<lang>/LC_MESSAGES/*.mo

`compile` also reports strings missing from or no longer used by each .po file.
"""
import ast
import glob
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_DIR = os.path.join(ROOT, "unlimited_svg")
PO_DIR = os.path.join(ROOT, "po")
DOMAIN = "unlimited_svg"
INX_ATTRS = ("gui-text", "gui-description", "name")
INX_TEXT_TAGS = ("name", "label", "option", "item")
CALL = re.compile(r"\b_\(\s*((?:\"(?:[^\"\\]|\\.)*\"\s*)+)\)")


# --------------------------------------------------------------------------
def extract():
    """Return {msgid: [source locations]} in first-seen order."""
    found = {}

    def add(msgid, where):
        if msgid and msgid.strip():
            found.setdefault(msgid, []).append(where)

    for inx in sorted(glob.glob(os.path.join(EXT_DIR, "*.inx"))):
        rel = os.path.relpath(inx, ROOT)
        for el in ET.parse(inx).iter():
            tag = el.tag.split("}")[-1]
            if el.get("translatable") == "no":
                continue
            for attr in ("gui-text", "gui-description"):
                add(el.get(attr), rel)
            if tag == "submenu":
                add(el.get("name"), rel)
            if tag in INX_TEXT_TAGS and el.text:
                add(el.text.strip(), rel)
    for py in sorted(glob.glob(os.path.join(EXT_DIR, "*.py"))):
        rel = os.path.relpath(py, ROOT)
        src = open(py, encoding="utf-8").read()
        for match in CALL.finditer(src):
            line = src.count("\n", 0, match.start()) + 1
            add(ast.literal_eval("(" + match.group(1) + ")"), "%s:%d" % (rel, line))
    return found


def po_quote(text):
    text = text.replace("\\", "\\\\").replace('"', '\\"').replace("\t", "\\t")
    parts = text.split("\n")
    if len(parts) == 1:
        return '"%s"' % parts[0]
    lines = ['""'] + ['"%s\\n"' % p for p in parts[:-1]]
    if parts[-1]:
        lines.append('"%s"' % parts[-1])
    return "\n".join(lines)


def write_pot():
    os.makedirs(PO_DIR, exist_ok=True)
    out = ['msgid ""', 'msgstr ""',
           '"Content-Type: text/plain; charset=UTF-8\\n"',
           '"Content-Transfer-Encoding: 8bit\\n"', ""]
    for msgid, where in extract().items():
        out.append("#: " + " ".join(sorted(set(where))))
        if "{" in msgid:
            out.append("#, python-brace-format")
        out.append("msgid " + po_quote(msgid))
        out.append('msgstr ""')
        out.append("")
    path = os.path.join(PO_DIR, DOMAIN + ".pot")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    print("wrote", os.path.relpath(path, ROOT))


# --------------------------------------------------------------------------
def parse_po(path):
    """Return {msgid: msgstr}, skipping fuzzy and untranslated entries."""
    entries, cur, key, fuzzy = {}, {}, None, False

    def flush():
        nonlocal cur, fuzzy
        if "msgid" in cur and cur.get("msgstr") and not fuzzy:
            entries[cur["msgid"]] = cur["msgstr"]
        elif "msgid" in cur and cur["msgid"] == "":
            entries[""] = cur.get("msgstr", "")
        cur, fuzzy = {}, False

    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line:
            flush()
            key = None
            continue
        if line.startswith("#,") and "fuzzy" in line:
            fuzzy = True
            continue
        if line.startswith("#"):
            continue
        m = re.match(r"(msgid|msgstr)\s+(\".*\")$", line)
        if m:
            if m.group(1) == "msgid" and "msgid" in cur:
                flush()
            key = m.group(1)
            cur[key] = ast.literal_eval(m.group(2))
        elif line.startswith('"') and key:
            cur[key] += ast.literal_eval(line)
    flush()
    return entries


def write_mo(entries, path):
    keys = sorted(entries)
    ids = b"".join(k.encode("utf-8") + b"\0" for k in keys)
    strs = b"".join(entries[k].encode("utf-8") + b"\0" for k in keys)
    n = len(keys)
    keystart = 7 * 4 + 16 * n
    valuestart = keystart + len(ids)
    koffsets, voffsets, ko, vo = [], [], 0, 0
    for k in keys:
        kb, vb = k.encode("utf-8"), entries[k].encode("utf-8")
        koffsets += [len(kb), keystart + ko]
        voffsets += [len(vb), valuestart + vo]
        ko += len(kb) + 1
        vo += len(vb) + 1
    header = struct.pack("Iiiiiii", 0x950412DE, 0, n, 7 * 4, 7 * 4 + n * 8, 0, 0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(header + struct.pack("%di" % (2 * n), *koffsets)
                 + struct.pack("%di" % (2 * n), *voffsets) + ids + strs)


def compile_all():
    wanted = set(extract())
    status = 0
    for po in sorted(glob.glob(os.path.join(PO_DIR, "*.po"))):
        lang = os.path.splitext(os.path.basename(po))[0]
        entries = parse_po(po)
        have = set(entries) - {""}
        missing, unused = wanted - have, have - wanted
        for msgid in sorted(missing):
            print("[%s] missing: %r" % (lang, msgid[:70]))
        for msgid in sorted(unused):
            print("[%s] unused:  %r" % (lang, msgid[:70]))
        for msgid in have:
            if set(re.findall(r"\{\w+", msgid)) != set(re.findall(r"\{\w+", entries[msgid])):
                print("[%s] placeholders differ: %r" % (lang, msgid[:70]))
                status = 1
        mo = os.path.join(EXT_DIR, "locale", lang, "LC_MESSAGES", DOMAIN + ".mo")
        write_mo(entries, mo)
        print("[%s] %d/%d strings -> %s" % (lang, len(have & wanted), len(wanted),
                                           os.path.relpath(mo, ROOT)))
    return status


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "pot":
        write_pot()
    elif cmd == "compile":
        sys.exit(compile_all())
    else:
        print(__doc__)
        sys.exit(2)
