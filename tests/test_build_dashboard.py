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
    assert set(data) == {"crops", "districts", "sensitive", "reclaim", "backtest", "sources", "meta"}
    assert len(data["districts"]) == 15 and any(c["tables"] for c in data["crops"])
    assert "sample" not in (bd.APP / "dashboard.template.html").read_text(encoding="utf-8").lower()   # no placeholder values left


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_inline_scripts_parse(page, tmp_path):
    for i, body in enumerate(re.findall(r"<script>(.*?)</script>", page, re.S)):
        f = tmp_path / f"s{i}.js"
        f.write_text(body, encoding="utf-8")
        subprocess.run(["node", "--check", str(f)], check=True)
