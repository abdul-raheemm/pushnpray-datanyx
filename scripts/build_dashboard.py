"""Build the self-contained dashboard pages: template + engine.js (+ world.js, ai.js, hall.js) + the JSON bundle in one HTML file.

One file because the shared link blocks outside fetches and file:// blocks local ones.
Run from the repo root:  python scripts/build_dashboard.py
Edit the *.template.html files, never the outputs below (they are overwritten).
  dashboard.template.html -> dashboard.html (shared link) + index.html (opens from the folder)   classic dashboard
  world.template.html     -> world.html     (shared link) + world_index.html                    3D salt-land survey
  ../farmer/farmer.template.html -> ../farmer/public/index.html (served by the Cloudflare Worker)  farmer voice page
"""
import base64
import csv
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from cropwise.checks import DATA  # noqa: E402
from cropwise.data import load_all  # noqa: E402
from export_json import bundle, climate  # noqa: E402

APP = ROOT / "app" / "prototype"
HEAD = ('<!doctype html>\n<html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n')
# template -> (fragment for the claude.ai link or None, full pages). The Worker also serves both dashboards
# at /dashboard/ and /world/, where the AI features work (claude.ai pages cannot call outside servers).
PAGES = {"dashboard.template.html": ("dashboard.html", ["index.html", "../farmer/public/dashboard/index.html"]),
         "world.template.html": ("world.html", ["world_index.html", "../farmer/public/world/index.html"]),
         "../farmer/farmer.template.html": (None, ["../farmer/public/index.html"])}   # paths relative to app/prototype
REQUIRED = ("/*@ENGINE@*/", "/*@DATA@*/null")
IMG = APP / "img"   # crop photos (Wikimedia Commons, openly licensed) + credits.csv; copied to the Worker's public/img


def images(crops, inline):
    """Crop photos keyed by scientific name, with their credit. inline=True embeds them (the claude.ai link cannot load
    outside files), limited to crops a dashboard can show (scored, or food with nutrition values) to keep the page small."""
    show = {c["scientific_name"] for c in crops if c["evidence_grade"] != "D" or (c["is_food"] == "yes" and c["energy_kcal_100g"] is not None)}
    out = {}
    with open(IMG / "credits.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if inline and r["scientific_name"] not in show:
                continue
            src = ("data:image/jpeg;base64," + base64.b64encode((IMG / r["image_file"]).read_bytes()).decode()) if inline else "img/" + r["image_file"]
            out[r["scientific_name"]] = {"src": src, "caption": r["caption"], "author": r["author"], "licence": r["licence"],
                                         "licence_url": r["licence_url"], "page": r["file_page"]}
    return out


def build(template="dashboard.template.html", data_dir=DATA):
    """Return the page fragment (for the artifact publish) with every slot in the template filled."""
    page = (APP / template).read_text(encoding="utf-8")
    data = {k.removesuffix(".json"): v for k, v in bundle(load_all(data_dir), climate(data_dir), data_dir).items()}
    slots = {
        "/*@ENGINE@*/": (APP / "engine.js").read_text(encoding="utf-8"),
        "/*@WORLD@*/": (APP / "world.js").read_text(encoding="utf-8"),
        "/*@AI@*/": (APP / "ai.js").read_text(encoding="utf-8"),
        "/*@HALL@*/": (APP / "hall.js").read_text(encoding="utf-8"),
        "/*@DATA@*/null": json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\u003c"),
        "/*@IMAGES@*/null": json.dumps(images(data["crops"], inline="farmer" not in template), ensure_ascii=False).replace("<", "\u003c"),
    }
    for marker, text in slots.items():
        n = page.count(marker)
        if n > 1 or (n == 0 and marker in REQUIRED):
            raise ValueError(f"{template} must contain {marker} exactly once")
        if n and "</script" in text.lower():
            raise ValueError(f"{marker} content must not contain </script")
        page = page.replace(marker, text)
    return page


if __name__ == "__main__":
    pub = APP / "../farmer/public/img"   # the farmer page loads its photos from the Worker, one by one, only when shown
    pub.mkdir(parents=True, exist_ok=True)
    for f in IMG.glob("*.jpg"):
        shutil.copy(f, pub / f.name)
    for template, (fragment_name, full_names) in PAGES.items():
        fragment = build(template)
        if fragment_name:
            (APP / fragment_name).write_text(fragment, encoding="utf-8")
        for full_name in full_names:
            full = (APP / full_name).resolve()
            full.parent.mkdir(parents=True, exist_ok=True)
            full.write_text(HEAD + fragment, encoding="utf-8")
            print(f"wrote {full.relative_to(ROOT)} ({len(fragment.encode('utf-8')):,} bytes)")
