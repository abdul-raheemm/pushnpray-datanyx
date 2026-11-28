"""Build the self-contained dashboard: template + engine.js + the JSON bundle in one HTML file.

One file because the shared link blocks outside fetches and file:// blocks local ones.
Run from the repo root:  python scripts/build_dashboard.py
Edit app/prototype/dashboard.template.html (never dashboard.html / index.html, they are overwritten).
"""
import json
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


def build(data_dir=DATA):
    """Return the page fragment (for the artifact publish) with engine and data inlined."""
    page = (APP / "dashboard.template.html").read_text(encoding="utf-8")
    engine = (APP / "engine.js").read_text(encoding="utf-8")
    data = {k.removesuffix(".json"): v for k, v in bundle(load_all(data_dir), climate(data_dir)).items()}
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\u003c")
    for marker in ("/*@ENGINE@*/", "/*@DATA@*/null"):
        if page.count(marker) != 1:
            raise ValueError(f"template must contain {marker} exactly once")
    if "</script" in engine.lower():
        raise ValueError("engine.js must not contain </script")
    return page.replace("/*@ENGINE@*/", engine).replace("/*@DATA@*/null", text)


if __name__ == "__main__":
    fragment = build()
    (APP / "dashboard.html").write_text(fragment, encoding="utf-8")
    (APP / "index.html").write_text(HEAD + fragment, encoding="utf-8")
    print(f"wrote app/prototype/dashboard.html and index.html ({len(fragment.encode('utf-8')):,} bytes)")
