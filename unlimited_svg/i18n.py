"""Translations for the extension and its command-line client.

English is the source language. Catalogues live in locale/<lang>/LC_MESSAGES/
next to this file (the same place Inkscape looks for the .inx strings).

Choosing the language:
- Inkscape sets LANGUAGE only when its interface language is set explicitly.
  With "System default", GUI apps (macOS Dock, Windows Start menu) usually get
  no LANG either, and gettext would fall back to English while Inkscape itself
  shows its interface in the system language. So, when running under Inkscape,
  the order is: LANGUAGE, Inkscape's interface language preference, the
  system's interface language, then LC_ALL / LC_MESSAGES / LANG.
- From a terminal, the usual LANGUAGE / LC_ALL / LC_MESSAGES / LANG come first.
"""
import gettext
import locale
import os
import re
import subprocess
import sys

DOMAIN = "unlimited_svg"
LOCALE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "locale")
_ENV_VARS = ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG")


def _meaningful(value):
    return bool(value) and value.split(".")[0] not in ("C", "POSIX", "")


def _expand(tags):
    """'es-ES' -> ['es_ES', 'es'], keeping order and dropping duplicates."""
    out = []
    for tag in tags:
        tag = tag.strip().replace("-", "_").split(".")[0].split("@")[0]
        for candidate in (tag, tag.split("_")[0]):
            if candidate and candidate not in out:
                out.append(candidate)
    return out


def _inkscape_ui_language():
    """The interface language set in Inkscape's preferences, if any."""
    candidates = []
    if os.environ.get("INKSCAPE_PROFILE_DIR"):
        candidates.append(os.environ["INKSCAPE_PROFILE_DIR"])
    home = os.path.expanduser("~")
    candidates += [
        os.path.join(home, "Library", "Application Support", "org.inkscape.Inkscape",
                     "config", "inkscape"),
        os.path.join(os.environ.get("APPDATA", ""), "inkscape"),
        os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(home, ".config"),
                     "inkscape"),
    ]
    for folder in candidates:
        path = os.path.join(folder, "preferences.xml")
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        match = re.search(r'<group[^>]*\bid="ui"[^>]*>', text)
        if match:
            lang = re.search(r'\blanguage="([^"]*)"', match.group(0))
            if lang and lang.group(1).strip():
                return lang.group(1).strip()
        return None
    return None


def _system_ui_languages():
    """The operating system's interface languages, most preferred first."""
    try:
        if sys.platform == "darwin":
            out = subprocess.run(["defaults", "read", "-g", "AppleLanguages"],
                                 capture_output=True, text=True, timeout=3).stdout
            return re.findall(r'"?([A-Za-z]{2,3}(?:[-_][A-Za-z0-9]+)*)"?\s*[,)]', out)
        if sys.platform.startswith("win"):
            import ctypes
            lcid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            name = locale.windows_locale.get(lcid)
            return [name] if name else []
        name = locale.getlocale(locale.LC_MESSAGES)[0] if hasattr(locale, "LC_MESSAGES") \
            else locale.getlocale()[0]
        return [name] if name else []
    except Exception:
        return []


def _languages():
    env = [os.environ[v] for v in _ENV_VARS if _meaningful(os.environ.get(v, ""))]
    under_inkscape = os.environ.get("UNLIMITED_SVG_UNDER_INKSCAPE") == "1"
    if under_inkscape:
        tags = []
        if _meaningful(os.environ.get("LANGUAGE", "")):
            tags += os.environ["LANGUAGE"].split(":")
        ui = _inkscape_ui_language()
        if ui:
            tags.append(ui)
        tags += _system_ui_languages()
        tags += [t for v in env for t in v.split(":")]
    elif env:
        return None             # let gettext read the environment as usual
    else:
        tags = _system_ui_languages()
    return _expand(tags) or None


_translation = gettext.translation(DOMAIN, LOCALE_DIR, languages=_languages(), fallback=True)
_ = _translation.gettext
