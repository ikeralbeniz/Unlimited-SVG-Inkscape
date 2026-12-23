#!/usr/bin/env python3
"""Build the release zip: dist/unlimited_svg-<version>.zip

    python3 tools/build_release.py            # version from unlimited_svg/hf_client.py
    python3 tools/build_release.py v0.1.0     # fails if it does not match the code

The zip holds a single `unlimited_svg/` folder, ready to unzip into Inkscape's
user extensions folder. Translations are compiled first.
"""
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = "unlimited_svg"
SKIP_DIRS = {"__pycache__"}
SKIP_EXT = (".pyc", ".pyo")
EXTRA = ("LICENSE", "README.md", "README.es.md", "CHANGELOG.md")


def code_version():
    src = open(os.path.join(ROOT, EXT, "hf_client.py"), encoding="utf-8").read()
    return re.search(r'^__version__ = "([^"]+)"', src, re.M).group(1)


def main(argv):
    version = code_version()
    if argv:
        wanted = argv[0].lstrip("v")
        if wanted != version:
            print("Tag version %s does not match __version__ %s" % (wanted, version))
            return 1
    if subprocess.call([sys.executable, os.path.join(ROOT, "tools", "i18n_tool.py"),
                        "compile"]) != 0:
        return 1

    dist = os.path.join(ROOT, "dist")
    os.makedirs(dist, exist_ok=True)
    target = os.path.join(dist, "%s-%s.zip" % (EXT, version))
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for folder, dirs, files in os.walk(os.path.join(ROOT, EXT)):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for name in sorted(files):
                if name.endswith(SKIP_EXT) or name == ".DS_Store":
                    continue
                path = os.path.join(folder, name)
                zf.write(path, os.path.relpath(path, ROOT))
        for name in EXTRA:
            path = os.path.join(ROOT, name)
            if os.path.isfile(path):
                zf.write(path, "%s/%s" % (EXT, name))
    print("built", os.path.relpath(target, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
