"""Translations for the extension and its command-line client.

English is the source language. Catalogues live in locale/<lang>/LC_MESSAGES/
next to this file (the same place Inkscape looks for the .inx strings). The
language follows LANGUAGE / LC_ALL / LC_MESSAGES / LANG, and Inkscape sets
LANGUAGE to its interface language when it runs an extension.
"""
import gettext
import os

DOMAIN = "unlimited_svg"
LOCALE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "locale")

_translation = gettext.translation(DOMAIN, LOCALE_DIR, fallback=True)
_ = _translation.gettext
