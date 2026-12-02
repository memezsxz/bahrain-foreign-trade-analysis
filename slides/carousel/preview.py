"""Render the carousel pages to PNG locally, to check the layout before publishing.

    uv run python slides/carousel/preview.py [page names...]

Strips the design-canvas wrapper from each project/*.dc.html, points uploaded
images (/_blob/<id>) at the local chart files, and screenshots each page with
headless Chrome at 1080x1440. Output: slides/carousel/preview/<name>.png
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT, CHARTS, OUT = HERE / "project", HERE / "charts", HERE / "preview"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT.mkdir(exist_ok=True)

# uploaded asset id -> local chart file
BLOBS = {}
for line in (HERE / "blobs.txt").read_text().splitlines():
    if line.strip():
        blob, name = line.split()
        BLOBS[blob] = (CHARTS / name).as_uri()

names = sys.argv[1:] or sorted(p.name.removesuffix(".dc.html") for p in PROJECT.glob("*.dc.html"))
for name in names:
    src = (PROJECT / f"{name}.dc.html").read_text()
    body = src[src.index("<x-dc>") + 6: src.index("</x-dc>")]
    head = re.search(r"<helmet>(.*?)</helmet>", body, re.S).group(1)
    body = re.sub(r"<helmet>.*?</helmet>", "", body, flags=re.S)
    body = re.sub(r"/_blob/([0-9a-f]{32})", lambda m: BLOBS.get(m.group(1), m.group(0)), body)
    html = OUT / f"{name}.html"
    html.write_text(f"<!doctype html><html><head><meta charset='utf-8'>{head}</head><body>{body}</body></html>")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    "--window-size=1080,1440", "--virtual-time-budget=4000", f"--screenshot={OUT / f'{name}.png'}", html.as_uri()],
                   check=True, capture_output=True)
    html.unlink()
    print("rendered", f"preview/{name}.png")
