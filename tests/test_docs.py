import subprocess
import sys
from pathlib import Path

import pdoc.doc
import pytest

import pygourmet
import pygourmet.shop

REPO_ROOT = Path(__file__).parents[1]


def _is_public(member: pdoc.doc.Doc) -> bool:
    return not member.name.startswith("_") and "@private" not in member.docstring


@pytest.mark.parametrize("module", [pygourmet, pygourmet.shop])
def test_docs_公開メンバーに説明がある(module):
    missing = []
    for cls in pdoc.doc.Module(module).classes:
        # 継承したもの (BaseModel のメソッドなど) は対象外
        members = [m for m in cls.own_members if _is_public(m)]
        missing += [m.fullname for m in [cls, *members] if not m.docstring]

    assert missing == []


def test_docs_トップページに概要と公開APIが載る(tmp_path):
    # NOTE README.md は配布パッケージに含まれない. tox はパッケージをインストールしてテストするため,
    # import 済みの pygourmet ではなく, リポジトリのソースから生成する
    subprocess.run(
        [sys.executable, "-m", "pdoc", "src/pygourmet", "-o", str(tmp_path)],
        cwd=REPO_ROOT,
        check=True,
    )
    html = (tmp_path / "pygourmet.html").read_text(encoding="utf-8")

    # README.md から取り込んだ範囲. 見出しを変えたら __init__.py の include も直す
    assert 'id="install"' in html
    assert 'id="how-to-use"' in html
    assert "CONTRIBUTING.md" not in html
    for name in ["Api", "Option", "SearchError", "Shop"]:
        assert f'<section id="{name}">' in html
    # 個数に上限がある項目の型に, pydantic の内部表現が出ない
    assert "FieldInfo(" not in html
