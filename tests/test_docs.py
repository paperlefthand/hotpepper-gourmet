import pdoc
import pdoc.doc
import pytest

import pygourmet
import pygourmet.shop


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
    pdoc.pdoc("pygourmet", output_directory=tmp_path)
    html = (tmp_path / "pygourmet.html").read_text(encoding="utf-8")

    # README.md から取り込んだ範囲. 見出しを変えたら __init__.py の include も直す
    assert 'id="install"' in html
    assert 'id="how-to-use"' in html
    assert "CONTRIBUTING.md" not in html
    for name in ["Api", "Option", "SearchError", "Shop"]:
        assert f'<section id="{name}">' in html
