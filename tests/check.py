#!/usr/bin/env python3
"""Compile with a local library and check warning-free output and list baselines.

Usage: python tests/check.py --typst /path/to/typst [--output /tmp/cv-tests]
Requires Python 3.11+ and PyMuPDF (pip install pymupdf) for PDF inspection.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib

import fitz

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--typst", default="typst")
parser.add_argument("--package-cache-path")
parser.add_argument("--library", type=Path, help="Optional baseline lib.typ to test")
parser.add_argument("--output", type=Path)
args = parser.parse_args()
repo = Path(__file__).resolve().parents[1]
out = args.output or Path(tempfile.mkdtemp(prefix="cv-regression-"))
out.mkdir(parents=True, exist_ok=True)
shutil.copyfile(args.library or repo / "lib.typ", out / "lib.typ")
source = (repo / "tests/regression.typ").read_text().replace('"../lib.typ"', '"lib.typ"')
(out / "regression.typ").write_text(source)
package = tomllib.loads((repo / "typst.toml").read_text())["package"]
package_import = f'"@preview/{package["name"]}:{package["version"]}"'
source = (repo / "template/main.typ").read_text()
if source.count(package_import) != 1:
    raise SystemExit(f"Expected template/main.typ to import {package_import} exactly once")
source = source.replace(package_import, '"lib.typ"', 1).replace(
    "#show: resume.with(",
    '#show: resume.with(\n  font-settings: (font-family: "Libertinus Serif", '
    'font-size: 10pt, author-font-size: 25pt, lang: "en"),',
    1,
)
(out / "main.typ").write_text(source)
errors = []
for name in ("regression", "main"):
    cmd = [args.typst, "compile"]
    if args.package_cache_path:
        cmd += ["--package-cache-path", args.package_cache_path]
    result = subprocess.run(cmd + [str(out / f"{name}.typ"), str(out / f"{name}.pdf")],
                            capture_output=True, text=True)
    (out / f"{name}.log").write_text(result.stderr)
    if result.returncode:
        raise SystemExit(result.stderr)
    if "warning:" in result.stderr:
        errors.append(f"{name}: compiler warning (see {out / (name + '.log')})")

with fitz.open(out / "regression.pdf") as doc:
    spans = [(p.number, s) for p in doc for b in p.get_text("rawdict")["blocks"]
             for line in b.get("lines", []) for s in line["spans"]]
    # Each bullet must share its first line's baseline, even for wrapped and nested items.
    markers = [(page, c) for page, s in spans for c in s["chars"] if c["c"] in "•◦●∘"]
    for prefix in ("BulletOne", "BulletTwo", "BulletThree", "BulletWrap", "EntryTitle", "EntryDetail"):
        page, span = next((p, s) for p, s in spans if prefix in "".join(c["c"] for c in s["chars"]))
        index = "".join(c["c"] for c in span["chars"]).index(prefix)
        body = span["chars"][index]
        candidates = [s for p, s in markers if p == page and s["origin"][0] < body["origin"][0]]
        marker = min(candidates, key=lambda s: abs(s["origin"][1] - body["origin"][1]))
        delta = abs(marker["origin"][1] - body["origin"][1])
        print(f"{prefix}: marker baseline offset {delta:.3f} pt")
        # Allow subpixel font-weight metric differences in older Typst versions.
        if delta > 0.25:
            errors.append(f"{prefix}: marker baseline differs by {delta:.3f} pt")
    text = "\n".join(p.get_text() for p in doc)
    for content in ("1. NumberOne", "2. NumberTwo", "1. NestedNumber", "1. HelperOne", "2. HelperTwo"):
        if content not in text:
            errors.append(f"Missing numbered-list content: {content}")
    links = {link.get("uri") for p in doc for link in p.get_links()}
    for uri in ("https://example.com/default", "https://example.com/custom"):
        if uri not in links:
            errors.append(f"Missing icon link: {uri}")

with fitz.open(out / "main.pdf") as doc:
    text = "\n".join(p.get_text() for p in doc)
    for content in ("Google Research", "University Name", "Reference Person 3"):
        if content not in text:
            errors.append(f"Missing template content: {content}")
    print(f"Full template: {len(doc)} pages")

if errors:
    raise SystemExit("FAIL\n" + "\n".join(errors))
print(f"PASS — warning-free compilation, list alignment, numbered content, icon links; PDFs in {out}")
