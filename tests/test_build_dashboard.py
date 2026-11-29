import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("build_dashboard", Path(__file__).parent.parent / "scripts" / "build_dashboard.py")
bd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bd)


@pytest.fixture(scope="module")
def page():
    return bd.build()


def test_engine_and_real_data_are_inlined(page):
    assert "/*@ENGINE@*/" not in page and "/*@DATA@*/" not in page and "CropwiseEngine = factory()" in page
    data = json.loads(re.search(r"window\.CROPWISE_DATA = (.*?);</script>", page, re.S).group(1))
    assert set(data) == {"crops", "districts", "sensitive", "reclaim", "backtest", "sources", "meta", "seeds", "kvks", "practices"}
    assert len(data["districts"]) == 15 and any(c["tables"] for c in data["crops"])
    assert "sample" not in (bd.APP / "dashboard.template.html").read_text(encoding="utf-8").lower()   # no placeholder values left


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_inline_scripts_parse(page, tmp_path):
    for i, body in enumerate(re.findall(r"<script>(.*?)</script>", page, re.S)):
        f = tmp_path / f"s{i}.js"
        f.write_text(body, encoding="utf-8")
        subprocess.run(["node", "--check", str(f)], check=True)


@pytest.fixture(scope="module")
def world_page():
    return bd.build("world.template.html")


def test_world_page_has_engine_world_and_data(world_page):
    assert all(m not in world_page for m in ("/*@ENGINE@*/", "/*@WORLD@*/", "/*@DATA@*/"))
    assert "CropwiseEngine = factory()" in world_page and "CropwiseWorld = factory()" in world_page
    assert json.loads(re.search(r'<script type="importmap">(.*?)</script>', world_page, re.S).group(1))["imports"]["three"].startswith(
        "https://cdn.jsdelivr.net/npm/three@0.160.0/")                      # pinned, on the artifact CDN allowlist


def test_classic_dashboard_is_untouched_by_the_world_build(page):
    assert page == (bd.APP / "dashboard.html").read_text(encoding="utf-8")   # committed output = fresh build
    assert "CropwiseWorld" not in page


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_world_scripts_parse(world_page, tmp_path):
    for i, body in enumerate(re.findall(r"<script>(.*?)</script>", world_page, re.S)):
        (tmp_path / f"w{i}.js").write_text(body, encoding="utf-8")
        subprocess.run(["node", "--check", str(tmp_path / f"w{i}.js")], check=True)
    module = re.search(r'<script type="module">(.*?)</script>', world_page, re.S).group(1)
    (tmp_path / "app.mjs").write_text(module, encoding="utf-8")
    subprocess.run(["node", "--check", str(tmp_path / "app.mjs")], check=True)


def test_ai_switch_is_declared_before_the_first_render():
    # A `let` read before its declaration throws and breaks the first render (seen on the classic page).
    for name, first in (("dashboard.template.html", "\nsetView(location.hash"), ("world.template.html", "\nrun('district');")):
        src = (bd.APP / name).read_text(encoding="utf-8")
        assert src.index("let AI_ON") < src.index(first), name
