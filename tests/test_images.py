"""Crop photos: every image has a complete open-licence credit, the farmer page links to files the Worker serves,
and the dashboard embeds only the photos it can show."""
import csv
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
IMG = ROOT / "app" / "prototype" / "img"
OPEN = re.compile(r"^(CC BY(-SA)? [0-9.]+|CC0|Public domain)$")


def build_module():
    spec = importlib.util.spec_from_file_location("bd", ROOT / "scripts" / "build_dashboard.py")
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    return bd


def rows():
    with open(IMG / "credits.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_every_photo_has_an_open_licence_credit_and_a_file():
    from cropwise.data import load_all
    species = {c["scientific_name"] for c in load_all().crops}
    for r in rows():
        assert OPEN.match(r["licence"]), r
        assert r["author"] and r["file_page"].startswith("https://commons.wikimedia.org/wiki/File:"), r
        assert (IMG / r["image_file"]).stat().st_size < 150_000, r      # small enough for mobile data
        assert r["scientific_name"] in species, r


def test_farmer_page_loads_photos_from_the_worker_and_dashboard_embeds_only_what_it_shows():
    bd = build_module()
    farmer = bd.build("../farmer/farmer.template.html")
    dash = bd.build("dashboard.template.html")
    assert "/*@IMAGES@*/" not in farmer and "/*@IMAGES@*/" not in dash
    assert '"src": "img/gossypium_herbaceum.jpg"' in farmer and "data:image" not in farmer
    assert dash.count("data:image/jpeg;base64,") == 5                     # cotton, wheat, mustard + cumin, bajra (hall)
    assert "salvadora_persica" not in dash and "Salvadora persica" not in dash.split("CROPWISE_IMAGES")[1][:2000]
