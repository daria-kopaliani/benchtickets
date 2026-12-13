#!/usr/bin/env python3
"""Prints each template page to a US Letter PDF, and renders page 1 to preview.png.

The PDF source is the built template page itself (<slug>/index.html): its print CSS hides the site and
prints only the sheets from source/sheets/. build.py runs this script after it writes the pages.

Needs: Google Chrome or Chromium (headless --print-to-pdf) and pdftoppm (poppler) for the preview.
Set CHROME=/path/to/chrome to choose a browser. Chrome writes the time into /CreationDate and /ModDate;
this script replaces those digits with a fixed date, so the same Chrome version gives the same bytes.

Run: python3 make_pdfs.py [slug ...]
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
FIXED_DATE = b"20261213000000"  # yyyymmddHHMMSS; same length as Chrome's value, so offsets do not move
PREVIEW_WIDTH = 600
CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
]


def find_chrome():
    for c in [os.environ.get("CHROME")] + CHROME_CANDIDATES:
        if c and (os.path.isfile(c) or shutil.which(c)):
            return c
    sys.exit("make_pdfs.py: Chrome or Chromium not found (set CHROME=/path/to/chrome)")


def print_pdf(chrome, source, target):
    profile = tempfile.mkdtemp(prefix="bench-pdf-")  # never touch a real browser profile
    try:
        subprocess.run([chrome, "--headless", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                        "--disable-extensions", "--hide-scrollbars", f"--user-data-dir={profile}",
                        "--no-pdf-header-footer", f"--print-to-pdf={target}", "file://" + source],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    with open(target, "rb") as f:
        data = f.read()
    data = re.sub(rb"(/(?:CreationDate|ModDate) \(D:)\d{14}", lambda m: m.group(1) + FIXED_DATE, data)
    with open(target, "wb") as f:
        f.write(data)


def render_preview(pdf, png):
    if not shutil.which("pdftoppm"):
        print("make_pdfs.py: pdftoppm not found; preview.png not updated")
        return
    stem = png[:-4]
    subprocess.run(["pdftoppm", "-png", "-f", "1", "-l", "1", "-singlefile",
                    "-scale-to-x", str(PREVIEW_WIDTH), "-scale-to-y", "-1", pdf, stem], check=True)


def main(slugs=None):
    slugs = slugs or sys.argv[1:]
    if not slugs:
        from build import TEMPLATES
        slugs = [t["slug"] for t in TEMPLATES]
    chrome = find_chrome()
    for slug in slugs:
        source = os.path.join(ROOT, slug, "index.html")
        pdf = os.path.join(ROOT, slug, slug + ".pdf")
        print_pdf(chrome, source, pdf)
        render_preview(pdf, os.path.join(ROOT, slug, "preview.png"))
        print(f"printed {slug}/{slug}.pdf ({os.path.getsize(pdf)} bytes)")


if __name__ == "__main__":
    main()
