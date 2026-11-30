"""Safety check for Old Image Helper.

Runs on GitHub for every change. It blocks a change from going live if the app
page is broken or if one of its built-in protections has been removed.
Plain-English messages on purpose: the owner may read them.
"""
import os
import re
import subprocess
import sys
import tempfile

PAGES = ["index.html", "preview.html"]

MUST_CONTAIN = {
    "qkrzhfwiodyuovrposop.supabase.co": "the connection to the database",
    "SUPABASE_ANON_KEY": "the database key",
    "async function persist": "the save function",
    "storageGetOrFail": "the check-before-saving protection",
    "Could not save — no connection": "the 'refuse to save when offline' protection",
    "PREVIEW_MODE": "the preview switch",
}
MUST_NOT_CONTAIN = {
    "service_role": "a secret database key (must never be in the page)",
    "sb_secret_": "a secret database key (must never be in the page)",
}
FILES_NEEDED = ["manifest.json", "icon-192.png", "icon-512.png", "apple-touch-icon.png"]

problems = []

for name in FILES_NEEDED:
    if not os.path.exists(name):
        problems.append(f"{name} is missing (the app's icon/logo needs it).")

for page in PAGES:
    if not os.path.exists(page):
        if page == "index.html":
            problems.append("index.html (the app itself) is missing.")
        continue
    html = open(page, encoding="utf-8").read()

    if not html.rstrip().endswith("</html>"):
        problems.append(f"{page}: the page looks cut off (it doesn't end properly).")

    for text, what in MUST_CONTAIN.items():
        if text not in html:
            problems.append(f"{page}: {what} is missing.")
    for text, what in MUST_NOT_CONTAIN.items():
        if text in html:
            problems.append(f"{page}: contains {what}.")
    if not re.search(r"async function storageSet\([^)]*\)\s*\{\s*if\s*\(\s*PREVIEW_MODE\s*\)", html):
        problems.append(f"{page}: the 'nothing is saved in preview' protection is missing.")
    if re.search(r"from\(\s*['\"]app_data['\"]\s*\)\s*\.delete\(", html):
        problems.append(f"{page}: tries to delete data rows, which the app must never do.")

    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, re.S | re.I)
    if not scripts:
        problems.append(f"{page}: the app's code is missing.")
    for i, code in enumerate(scripts, 1):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(code)
            path = f.name
        result = subprocess.run(["node", "--check", path], capture_output=True, text=True)
        if result.returncode != 0:
            lines = result.stderr.strip().splitlines()
            detail = next((l for l in lines if "Error" in l), lines[0] if lines else "unknown error")
            problems.append(f"{page}: code block {i} has an error and would break the app ({detail}).")

if problems:
    print("STOPPED: this change would break the app or remove a protection.\n")
    for p in problems:
        print(" - " + p)
    sys.exit(1)

print("All good: the app page is intact and all protections are in place.")
